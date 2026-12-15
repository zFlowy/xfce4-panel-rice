#!/bin/bash
read -r _ u1 n1 s1 i1 w1 irq1 sirq1 st1 _ < /proc/stat
sleep 0.5
read -r _ u2 n2 s2 i2 w2 irq2 sirq2 st2 _ < /proc/stat

cpu=$(awk -v u1=$u1 -v n1=$n1 -v s1=$s1 -v i1=$i1 -v w1=$w1 \
    -v u2=$u2 -v n2=$n2 -v s2=$s2 -v i2=$i2 -v w2=$w2 \
    -f /dev/stdin <<'EOF'
BEGIN {
  idle = (i2 + w2) - (i1 + w1)
  total = (u2+n2+s2+i2+w2+irq2+sirq2+st2) - (u1+n1+s1+i1+w1+irq1+sirq1+st1)
  cpu = (1 - idle/total) * 100
  printf "   %3.0f%%", cpu
}
EOF
)
ram=$(awk '/^MemTotal/{t=$2} /^MemAvailable/{a=$2} END{printf " |    %3.0f%%", (t-a)/t*100}' /proc/meminfo)

echo "<txt>${cpu}${ram}</txt>"
echo "<txtclick>xfce4-taskmanager</txtclick>"
echo "<tool></tool>"
