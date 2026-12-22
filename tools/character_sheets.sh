#!/usr/bin/env bash
# Usage from Studio root: bash tools/character_sheets.sh .cache/cast qa/cast
# Input is the still set from tools/capture_cast.py. A third dir can supply optional retakes.
set -euo pipefail
export MAGICK_THREAD_LIMIT=1 OMP_NUM_THREADS=1 LC_ALL=C.UTF-8
src=${1:-.cache/cast}
dest=${2:-qa/cast}
retakes=${3:-$src}
mkdir -p "$dest"
if command -v magick >/dev/null; then im=magick; else im=convert; fi
font_path(){ fc-match --format '%{file}' "$1"; }
heading=${CAST_SERIF:-$(font_path 'Noto Serif')}
body=${CAST_SANS:-$(font_path 'Manrope')}
bold=${CAST_BOLD:-$(font_path 'Manrope:style=Bold')}
night='#191926'; cream='#fff1dd'; amber='#ffbf77'; pale='#bdbacb'; edge='#434054'
ids=(krishna shiva guru boy student ila tata)
names=(Krishna Shiva 'Village teacher' 'Teasing boy' 'Testing student' Ila 'Tata Rudrayya')
details=(
  'Warrior topknot   /   Indigo vest and ivory pleats   /   Left hip knot   /   Right wrist seal thread'
  'Short waves   /   Vermilion tilak and gold studs   /   Saffron wrap from left shoulder to right waist'
  'Brushed-back greying hair   /   Moustache   /   Amber shoulder cloth and earth tones'
  'Close crop   /   Leaf-green vest   /   Plain village clothes'
  'Side-swept fringe   /   Clay-red vest   /   Plain village clothes'
  'Long braid with silver accents   /   Layered blue drape'
  'White hair and beard   /   Slate shoulder cloth with ivory edging'
)
views=('Front' 'Three-quarter' 'Profile' 'Back' 'Face studies')
angles=('0°' '40°' '86°' '180°' '+3°   /   −40°')
# Swatches are encoded authoring colors, not post-lighting samples.
swatches=(
  '24335c f4debb ad3621 e6a343 842629'
  '643927 c35331 7c2921 f5a234 9c3820'
  'd5b581 e3c38e 704435 db7b26 713920'
  '4f7254 e0bf8f 63412b 344c3b 7c5935'
  '994939 d8b277 714828 73342f 945129'
  '527aa3 99c7e1 395e7f a9d7ec 437ca4'
  'a46847 e8dcc2 517085 7793a1 d0c6ac'
)
base(){ args=(-size "$1" xc:"$night" -encoding UTF-8); }
label(){ args+=(-font "$1" -fill "$2" -pointsize "$3" -annotate "+$4+$5" "$6"); }
rect(){ args+=(-fill "$1" -draw "rectangle $2,$3 $4,$5"); }
frame(){
  local file="$src/$1.jpg"
  if [[ -f "$retakes/$1.jpg" ]]; then file="$retakes/$1.jpg"; fi
  [[ -f "$file" ]] || { echo "Missing $file" >&2; exit 1; }
  args+=('(' "$file" -resize "$2" ')' -geometry "+$3+$4" -composite)
}
save(){ "$im" "${args[@]}" -sampling-factor 4:4:4 -quality 95 -strip "$dest/$1.jpg"; }
base 2168x1156
rect "$amber" 40 33 47 45
label "$bold" "$amber" 17 62 46 'ARKIES ANIMATION STUDIO     /     ADRISHYA AGNI'
label "$heading" "$cream" 55 38 120 'Cast study'
label "$body" "$pale" 21 1588 116 'Sunforge terrace      /      Front view and close-up'
for i in "${!ids[@]}"; do
  id=${ids[i]}; x=$((40+i*300))
  frame "${id}4" 288x256 "$x" 158
  frame "${id}0" 288x576! "$x" 422
  label "$heading" "$cream" 25 "$x" 1039 "${names[i]}"
  label "$bold" "$amber" 15 "$x" 1071 "0$((i+1))     /     $id"
done
rect "$edge" 40 1091 2127 1092
label "$body" "$pale" 19 40 1128 'Each view follows its own actor. Heights are framed independently.'
label "$body" "$pale" 19 1510 1128 'Krishna wears the seal thread. All other designs are provisional.'
save Cast
for i in "${!ids[@]}"; do
  id=${ids[i]}; base 2060x1102
  rect "$amber" 40 33 47 45
  label "$bold" "$amber" 17 62 46 "ARKIES ANIMATION STUDIO     /     ADRISHYA AGNI      /      MODEL   0$((i+1))"
  label "$heading" "$cream" 55 38 120 "${names[i]}"
  status='PROPOSED MODEL'
  if [[ $i -eq 0 ]]; then status='SUNFORGE   +   SEAL THREAD'; fi
  label "$bold" "$pale" 17 1585 51 "$status"
  x=1585
  for hex in ${swatches[i]}; do rect "#$hex" "$x" 82 $((x+78)) 120; x=$((x+89)); done
  for j in 0 1 2 3 4; do
    x=$((40+j*390))
    if [[ $j -lt 4 ]]; then
      frame "${id}${j}" 380x760! "$x" 160
    else
      frame "${id}4" 420x374 "$x" 160
      frame "${id}5" 420x374 "$x" 545
    fi
    label "$bold" "$cream" 21 "$x" 957 "${views[j]}"
    label "$body" "$amber" 18 "$((x+274))" 957 "${angles[j]}"
  done
  rect "$edge" 40 982 2019 983
  label "$body" "$cream" 23 40 1027 "${details[i]}"
  label "$body" "$pale" 17 40 1068 "Rig ID    $id      /      Sunforge walk      /      Frame 38, second close-up at frame 40      /      48 fps"
  label "$body" "$pale" 17 1585 1068 "Left and right follow the actor."
  save "$id"
done
base 1240x638
rect "$amber" 40 33 47 45
label "$bold" "$amber" 15 62 46 'ARKIES ANIMATION STUDIO     /     ADRISHYA AGNI      /      KRISHNA'
label "$heading" "$cream" 37 39 106 'Right wrist seal thread'
for i in 0 1 2; do
  x=$((40+i*390))
  frame "knot$i" 380x380! "$x" 138
  label "$bold" "$amber" 17 "$x" 552 "$((-40*i))°"
done
rect "$edge" 40 573 1199 574
label "$body" "$pale" 18 40 608 'The black cord sits below the bracer on the actor’s right wrist. Each angle shows the same pose at frame 38.'
save Krishna_thread
