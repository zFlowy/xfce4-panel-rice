#!/bin/bash

# // CONFIGURATION //

# Replace latitude and longitude to match your location.
# (https://www.latlong.net/my-location-latitude-longitude)
LAT="00.000000"; LON="00.000000"

# Show/hide temperature unit.
# ("true" / "false")
SHOW_UNIT="false"

# Specify temperature unit.
# ("c"= celsius / "f"= fahrenheit)
TEMP_UNIT="c"

# Replace with your GenMon widget ID.
# (Panel Preferences > Items > hover your widget to see the ID)
GENMON_ID="genmon-22"


# // SCRIPT //

# Nerd Font Icons
I_SUNNY="󰖙"			# sunny
I_PARTLY="󰖕"			# partly cloudy
I_CLOUDY="󰖐"			# cloudy
I_FOG="󰖑"				# fog
I_PARTLY_RAIN="󰼳"		# partly rainy
I_RAIN="󰖗"				# rainy
I_POURING="󰖖"			# pouring
I_PARTLY_SNOW="󰼴"		# partly snowy
I_SNOW="󰖘"				# snowy
I_SNOW_HEAVY="󰼶"		# snowy heavy
I_LIGHTNING="󰖓"		# lightning
I_LIGHTNING_RAIN="󰙾"	# lightning rainy
I_HAIL="󰖒"				# hail
I_WINDY="󰖝"			# windy

get_icon() {
	case $1 in
	0)			echo "$I_SUNNY" ;;
	1)			echo "$I_SUNNY" ;;
	2)			echo "$I_PARTLY" ;;
	3)			echo "$I_CLOUDY" ;;
	45|48)		echo "$I_FOG" ;;
	51|53|55)	echo "$I_PARTLY_RAIN" ;;
	56|57)		echo "$I_PARTLY_SNOW" ;;
	61)			echo "$I_PARTLY_RAIN" ;;
	63)			echo "$I_RAIN" ;;
	65)			echo "$I_POURING" ;;
	66|67)		echo "$I_PARTLY_SNOW" ;;
	71)			echo "$I_PARTLY_SNOW" ;;
	73|77)		echo "$I_SNOW" ;;
	75)			echo "$I_SNOW_HEAVY" ;;
	80)			echo "$I_PARTLY_RAIN" ;;
	81)			echo "$I_RAIN" ;;
	82)			echo "$I_POURING" ;;
	85)			echo "$I_SNOW" ;;
	86)			echo "$I_SNOW_HEAVY" ;;
	95)			echo "$I_LIGHTNING" ;;
	96|99)		echo "$I_HAIL" ;;
	*)			echo "$I_CLOUDY" ;;
	esac
}

get_condition() {
	case $1 in
	0)			echo "Clear sky" ;;
	1)			echo "Mainly clear" ;;
	2)			echo "Partly cloudy" ;;
	3)			echo "Overcast" ;;
	45|48)		echo "Fog" ;;
	51|53|55)	echo "Drizzle" ;;
	56|57)		echo "Freezing drizzle" ;;
	61)			echo "Light rain" ;;
	63)			echo "Moderate rain" ;;
	65)			echo "Heavy rain" ;;
	66|67)		echo "Freezing rain" ;;
	71)			echo "Light snow" ;;
	73|77)		echo "Moderate snow" ;;
	75)			echo "Heavy snow" ;;
	80)			echo "Light rain showers" ;;
	81)			echo "Rain showers" ;;
	82)			echo "Heavy rain showers" ;;
	85)			echo "Light snow showers" ;;
	86)			echo "Heavy snow showers" ;;
	95)			echo "Thunderstorm" ;;
	96|99)		echo "Thunderstorm with hail" ;;
	*)			echo "Unknown" ;;
	esac
}

case "$TEMP_UNIT" in
    c) TEMP_UNIT="celsius" ;;
    *) TEMP_UNIT="fahrenheit" ;;
esac

if [ "$SHOW_UNIT" = "true" ]; then
    case "$TEMP_UNIT" in
        celsius) UNIT_SYMBOL=" °C" ;;
        *)       UNIT_SYMBOL=" °F" ;;
    esac
else
    UNIT_SYMBOL="°"
fi

DATA=$(curl -s --max-time 5 "https://api.open-meteo.com/v1/forecast?latitude=$LAT&longitude=$LON&current_weather=true&temperature_unit=$TEMP_UNIT")
TEMP=$(echo "$DATA" | grep -oP '"temperature":\K[0-9.-]+')
WMO=$(echo "$DATA" | grep -oP '"weathercode":\K[0-9]+')
ICON=$(get_icon "$WMO")
CONDITION=$(get_condition "$WMO")

echo "<txtclick>xfce4-panel --plugin-event=${GENMON_ID}:refresh:bool:true</txtclick>"

if [ -z "$TEMP" ]; then
	echo "<txt>⚠</txt>"
	echo "<tool>Connection error</tool>"
else
	TEMP_FMT=$(printf "%.1f" "$TEMP")
	echo "<txt><span>${ICON}</span> ${TEMP_FMT}${UNIT_SYMBOL}</txt>"
	echo "<tool>${CONDITION}</tool>"
fi
