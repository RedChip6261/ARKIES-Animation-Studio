set -eu
k=$1
n=$2
font=DejaVu-Sans
convert -size 1080x88 xc:'#192433' -font $font -fill '#e9c387' -pointsize 31 -gravity West -annotate +36+0 "$n     /     CEL STUDY     •     01" \
 \( "$k"0.png "$k"1.png "$k"2.png "$k"3.png +append \) \
 \( -size 1080x45 xc:'#192433' -font $font -fill white -pointsize 17 -gravity Center -annotate +0+0 'FRONT                           THREE-QUARTER                         PROFILE                              BACK' \) \
 \( "$k"4.png "$k"5.png "$k"6.png "$k"7.png +append -resize 1080x \) \
 \( -size 1080x54 xc:'#192433' -font $font -fill white -pointsize 17 -gravity Center -annotate +0+0 'ARKIES     /     ADRISHYA AGNI                •                BLENDER CPU                /                TECHNICAL REVIEW ONLY' \) \
 -append -quality 92 "$n.jpg"
