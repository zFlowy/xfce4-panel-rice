#!/usr/bin/env python3

import colorsys
import fcntl
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

# // OUTPUT COLOR CONTROLS //
# Use 'auto' for dynamic colors or a number between 0.0 and 1.0
ACCENT_SATURATION = 'auto'
ACCENT_LIGHTNESS = 'auto'

FG_SATURATION = 'auto'
FG_LIGHTNESS = 'auto'

BG_SATURATION = 'auto'
BG_LIGHTNESS = 'auto'

DEFAULT_ACCENT = '#bbbbbb'
DEFAULT_FG = '#e6e6e6'
DEFAULT_BG = '#000000'

XFCONF_CHANNEL = 'xfce4-desktop'
SAMPLE_SIZE = (64, 64)

# // SCRIPT
def get_runtime_dir() -> Path:
	runtime_dir = os.environ.get('XDG_RUNTIME_DIR')
	if runtime_dir and os.path.isdir(runtime_dir):
		return Path(runtime_dir)
	return Path.home() / '.cache'


def hls_to_hex(h: float, l: float, s: float) -> str:
	r, g, b = colorsys.hls_to_rgb(h, l, s)
	return '#{:02x}{:02x}{:02x}'.format(
		int(round(r * 255)),
		int(round(g * 255)),
		int(round(b * 255)),
	)


def get_active_workspace() -> int:
	try:
		output = subprocess.check_output(
			['xprop', '-root', '_NET_CURRENT_DESKTOP'],
			text=True,
			stderr=subprocess.DEVNULL,
		)
		match = re.search(r'=\s*(\d+)\s*$', output)
		if match:
			return int(match.group(1))
	except (OSError, subprocess.CalledProcessError, ValueError):
		pass
	print("Warning: couldn't read the active workspace; using workspace 0.")
	return 0


def query_xfconf_property(path: str) -> str:
	return subprocess.check_output(
		['xfconf-query', '-c', XFCONF_CHANNEL, '-p', path],
		text=True,
		stderr=subprocess.DEVNULL,
	).strip()


def output_hls_value(setting, automatic_value: float, setting_name: str) -> float:
	if isinstance(setting, str) and setting.strip().lower() == 'auto':
		return automatic_value
	try:
		value = float(setting)
	except (TypeError, ValueError) as exc:
		raise ValueError(f"{setting_name} must be 'auto' or a number from 0.0 to 1.0") from exc
	if not 0.0 <= value <= 1.0:
		raise ValueError(f"{setting_name} must be 'auto' or a number from 0.0 to 1.0")
	return value


def get_current_wallpaper():
	try:
		ws_idx = get_active_workspace()
		properties = subprocess.check_output(
			['xfconf-query', '-c', XFCONF_CHANNEL, '-l'],
			text=True,
			stderr=subprocess.DEVNULL,
		).splitlines()

		suffix = f'workspace{ws_idx}/last-image'
		candidates = [p.strip() for p in properties if p.strip().endswith(suffix)]
		if not candidates:
			candidates = [
				p.strip() for p in properties
				if p.strip().endswith(('monitor0/last-image', 'monitorVGA-1/last-image'))
			]

		for path in candidates:
			style_path = path.rsplit('/', 1)[0] + '/image-style'
			try:
				if int(query_xfconf_property(style_path)) == 0:
					continue
			except (OSError, subprocess.CalledProcessError, ValueError):
				pass

			try:
				wallpaper_path = query_xfconf_property(path)
			except (OSError, subprocess.CalledProcessError):
				continue

			if os.path.isfile(wallpaper_path):
				return wallpaper_path
		return None
	except (OSError, subprocess.CalledProcessError) as e:
		print(f"Error while getting wallpaper: {e}")
		return None


def extract_colors(image_path: str):
	try:
		with Image.open(image_path) as opened_image:
			img = ImageOps.exif_transpose(opened_image)
			img.thumbnail(SAMPLE_SIZE, Image.Resampling.LANCZOS)
			img = img.convert('RGB')
	except Exception as e:
		print(f"Error opening image {image_path}: {e}")
		return DEFAULT_ACCENT, DEFAULT_BG, DEFAULT_FG

	hue_bins = [
		{'count': 0, 'weight_sum': 0.0, 'r_w': 0.0, 'g_w': 0.0, 'b_w': 0.0}
		for _ in range(12)
	]
	all_bins = [
		{'count': 0, 'r_sum': 0, 'g_sum': 0, 'b_sum': 0, 'max_s': 0.0}
		for _ in range(12)
	]

	for r, g, b in img.getdata():
		h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
		idx = int((h * 12) % 12)

		ab = all_bins[idx]
		ab['count'] += 1
		ab['r_sum'] += r
		ab['g_sum'] += g
		ab['b_sum'] += b
		if s > ab['max_s']:
			ab['max_s'] = s

		if 0.15 <= l <= 0.85 and s > 0.0:
			weight = s ** 2.5
			hb = hue_bins[idx]
			hb['count'] += 1
			hb['weight_sum'] += weight
			hb['r_w'] += r * weight
			hb['g_w'] += g * weight
			hb['b_w'] += b * weight

	# Accent color
	best_accent = None
	max_score = 0.0
	for idx in range(12):
		neighbors = (hue_bins[(idx - 1) % 12], hue_bins[idx], hue_bins[(idx + 1) % 12])
		score = sum(n['weight_sum'] for n in neighbors)
		if score > max_score:
			max_score = score
			best_accent = {
				'count': sum(n['count'] for n in neighbors),
				'weight_sum': score,
				'r_w': sum(n['r_w'] for n in neighbors),
				'g_w': sum(n['g_w'] for n in neighbors),
				'b_w': sum(n['b_w'] for n in neighbors),
			}

	if not best_accent:
		for data in all_bins:
			if data['count'] > 0:
				score = data['count'] * (data['max_s'] + 0.1)
				if score > max_score:
					max_score = score
					best_accent = data

	if not best_accent or best_accent['count'] == 0:
		ar, ag, ab_val = 175.0, 142.0, 236.0
	elif 'weight_sum' not in best_accent:
		cnt = best_accent['count']
		ar, ag, ab_val = best_accent['r_sum'] / cnt, best_accent['g_sum'] / cnt, best_accent['b_sum'] / cnt
	else:
		w = best_accent['weight_sum']
		ar, ag, ab_val = best_accent['r_w'] / w, best_accent['g_w'] / w, best_accent['b_w'] / w

	ah, al, as_val = colorsys.rgb_to_hls(ar / 255.0, ag / 255.0, ab_val / 255.0)
	as_val = output_hls_value(ACCENT_SATURATION, as_val, 'ACCENT_SATURATION')
	al = output_hls_value(ACCENT_LIGHTNESS, max(al, 0.75), 'ACCENT_LIGHTNESS')
	accent_color = hls_to_hex(ah, al, as_val)

	fg_s = output_hls_value(FG_SATURATION, as_val, 'FG_SATURATION')
	fg_l = output_hls_value(FG_LIGHTNESS, max(al, 0.92), 'FG_LIGHTNESS')
	fg_color = hls_to_hex(ah, fg_l, fg_s)

	# Background color
	min_area_count = max(1, int((img.width * img.height) * 0.17))
	bin_summaries = []
	for data in all_bins:
		if data['count'] > 0:
			cnt = data['count']
			bh, bl, bs = colorsys.rgb_to_hls(
				(data['r_sum'] / cnt) / 255.0,
				(data['g_sum'] / cnt) / 255.0,
				(data['b_sum'] / cnt) / 255.0,
			)
			bin_summaries.append({'count': cnt, 'h': bh, 'l': bl, 's': bs})

	area_bins = [b for b in bin_summaries if b['count'] >= min_area_count] or bin_summaries
	dark_bins = [b for b in area_bins if b['l'] <= 0.40]
	candidates = dark_bins if dark_bins else bin_summaries
	chosen_dark = min(candidates, key=lambda x: x['l']) if candidates else None

	if not chosen_dark:
		bg_color = DEFAULT_BG
	else:
		bg_color = hls_to_hex(
			chosen_dark['h'],
			output_hls_value(BG_LIGHTNESS, min(chosen_dark['l'], 0.06), 'BG_LIGHTNESS'),
			output_hls_value(BG_SATURATION, min(chosen_dark['s'], 0.5), 'BG_SATURATION'),
		)

	return accent_color, bg_color, fg_color


def update_gtk_css(accent_color: str, bg_color: str, fg_color: str) -> bool:
	css_path = Path.home() / '.config' / 'gtk-3.0' / 'gtk.css'
	lock_dir = get_runtime_dir()
	lock_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
	lock_path = lock_dir / 'wallpaper-accent.lock'

	lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
	try:
		try:
			fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
		except BlockingIOError:
			print("Another wallpaper color update is already running.")
			return False

		if not css_path.is_file():
			print(f"GTK CSS file not found at {css_path}")
			return False

		content = css_path.read_text(encoding='utf-8')
		replacements = (
			(r'(@define-color\s+panel-accent-color\s+)#[0-9a-fA-F]{6}(\s*;)', rf'\g<1>{accent_color}\g<2>'),
			(r'(@define-color\s+panel-bg-color\s+)#[0-9a-fA-F]{6}(\s*;)', rf'\g<1>{bg_color}\g<2>'),
			(r'(@define-color\s+panel-fg-color\s+alpha\(\s*)#[0-9a-fA-F]{6}(\s*,\s*[^)]+\)\s*;)', rf'\g<1>{fg_color}\g<2>'),
		)

		new_content = content
		for pattern, repl in replacements:
			new_content, count = re.subn(pattern, repl, new_content)
			if not count:
				print("GTK CSS must define accent-color, bg-color, and fg-color using alpha(); no changes were written.")
				return False

		if new_content == content:
			print("GTK CSS colors are already up to date.")
			return True

		original_mode = stat.S_IMODE(css_path.stat().st_mode)
		temp_path = None
		try:
			temp_fd, temp_name = tempfile.mkstemp(prefix='.gtk.css.', dir=str(css_path.parent))
			temp_path = Path(temp_name)
			with os.fdopen(temp_fd, 'w', encoding='utf-8', newline='') as temp_file:
				temp_file.write(new_content)
				temp_file.flush()
				os.fsync(temp_file.fileno())
			os.chmod(temp_path, original_mode)
			os.replace(temp_path, css_path)
			temp_path = None
		finally:
			if temp_path is not None:
				temp_path.unlink(missing_ok=True)

		try:
			subprocess.run(
				['xfce4-panel', '-r'],
				check=True,
				stdout=subprocess.DEVNULL,
				stderr=subprocess.DEVNULL,
				timeout=10,
			)
		except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
			print("Notice: CSS was updated, but the panel did not restart cleanly.")
		return True
	except (OSError, UnicodeError) as e:
		print(f"Error updating GTK CSS: {e}")
		return False
	finally:
		os.close(lock_fd)


if __name__ == '__main__':
	wallpaper = get_current_wallpaper()
	if wallpaper:
		accent, bg, fg = extract_colors(wallpaper)
		print(f"Detected wallpaper: {wallpaper}")
		print(f"Extracted Accent Color: {accent}")
		print(f"Extracted Background Color (Clean Dark Minimalist): {bg}")
		print(f"Extracted Foreground Color: {fg}")
		update_gtk_css(accent, bg, fg)
	else:
		print("Couldn't get active image. Using default colors.")
		update_gtk_css(DEFAULT_ACCENT, DEFAULT_BG, DEFAULT_FG)
