#!/bin/sh
# Renders the share-preview cards (1200x630) into an output folder: sh research/og/make_og.sh <outdir>
set -e
here=$(cd "$(dirname "$0")" && pwd); out=${1:?output folder}; tmp=$(mktemp -d)
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
shot() {  # name, query string
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=1 \
    --window-size=1200,630 --virtual-time-budget=3000 --screenshot="$tmp/$1.png" "file://$here/card.html?$2" >/dev/null 2>&1
  sips -s format jpeg -s formatOptions 88 "$tmp/$1.png" --out "$out/$1.jpg" >/dev/null
}
shot home    "kind=home&img=profile.webp"
shot lsmi    "kind=paper&venue=ICCV%202021&img=lsmi.webp&title=LSMI%3A%20Large%20Scale%20Multi-Illuminant%20Dataset"
shot aid     "kind=paper&venue=CVPR%202024&img=aid.webp&title=Attentive%20Illumination%20Decomposition%20Model%20for%20Multi-Illuminant%20White%20Balancing"
shot ccmnet  "kind=paper&venue=ICCV%202025&img=ccmnet.webp&title=CCMNet%3A%20Leveraging%20Calibrated%20Color%20Correction%20Matrices%20for%20Cross-Camera%20Color%20Constancy"
shot gallery "kind=photo&img=gallery/${GALLERY:-01}.webp&title=Gallery"
