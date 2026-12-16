// Original local vector thumbnails. No network requests or user text in SVG.
const shapes = {
  Headphones:
    '<path d="M44 102V78a56 56 0 0 1 112 0v24" fill="none" stroke="url(#body)" stroke-width="16"/><path d="M44 84V74a56 56 0 0 1 112 0v10" fill="none" stroke="#fff" opacity=".35" stroke-width="2"/><g transform="rotate(-16 52 112)"><rect x="29" y="85" width="36" height="56" rx="17"/><rect x="49" y="80" width="25" height="67" rx="12" fill="#202938"/></g><g transform="rotate(16 148 112)"><rect x="135" y="85" width="36" height="56" rx="17"/><rect x="126" y="80" width="25" height="67" rx="12" fill="#202938"/></g>',
  Laptop:
    '<rect x="31" y="31" width="138" height="95" rx="6" fill="#202839"/><path d="M37 37h126v82H37z"/><path d="M37 92Q100 20 163 75v44H37" fill="#fff" opacity=".23"/><path d="M31 125h138l19 9-5 6H17l-5-6" fill="#798698"/>',
  Smartphone:
    '<rect x="59" y="13" width="79" height="139" rx="13" stroke="#343f4d" stroke-width="3"/><g fill="#152436" stroke="#bfccdb" stroke-width="2"><circle cx="76" cy="31" r="10"/><circle cx="76" cy="55" r="10"/><circle cx="96" cy="43" r="10"/></g><circle cx="99" cy="86" r="9" fill="white" opacity=".4"/>',
  Earphones:
    '<rect x="42" y="82" width="116" height="68" rx="27"/><path d="M42 107h116" stroke="white"/><g fill="#263348"><circle cx="65" cy="38" r="18"/><circle cx="135" cy="38" r="18"/><rect x="69" y="37" width="13" height="38" rx="6"/><rect x="118" y="37" width="13" height="38" rx="6"/></g>',
  Smartwatch:
    '<rect x="75" y="6" width="50" height="154" rx="16"/><rect x="56" y="33" width="88" height="98" rx="23" fill="#172331" stroke="#899393" stroke-width="4"/><circle cx="100" cy="82" r="29" fill="none" stroke="#74dec2" stroke-width="5"/><path d="M100 59v23l16 9" fill="none" stroke="white" stroke-width="4"/>',
  Mouse:
    '<rect x="57" y="16" width="86" height="134" rx="43"/><path d="M100 16v49m-42 4h84" stroke="#132232"/><rect x="94" y="34" width="12" height="24" rx="6" fill="#132232"/>',
  Camera:
    '<path d="M25 55h40l12-20h48l9 20h41v80H25z"/><circle cx="104" cy="91" r="42" fill="#243143" stroke="#abb4bd" stroke-width="5"/><circle cx="104" cy="91" r="29"/><circle cx="94" cy="80" r="9" fill="white" opacity=".5"/>',
  Keyboard:
    '<rect x="9" y="42" width="182" height="85" rx="8"/>' +
    Array.from(
      { length: 40 },
      (_, i) =>
        '<rect x="' +
        (17 + (i % 10) * 17) +
        '" y="' +
        (49 + Math.floor(i / 10) * 18) +
        '" width="14" height="15" rx="3" fill="#253041"/>'
    ).join(""),
  Fan:
    '<path d="M94 92h12v48h33v9H61v-9h33z"/><circle cx="100" cy="68" r="55" fill="none" stroke="#445568" stroke-width="4"/>' +
    [0, 120, 240]
      .map(
        (a) =>
          '<ellipse cx="100" cy="46" rx="15" ry="26" transform="rotate(' +
          a +
          ' 100 68)"/>'
      )
      .join(""),
  Blender:
    '<path d="M62 21h76l-12 76H74z" fill="#b8d6db"/><path d="M61 16h78v10H61zM73 94h54l9 53H64z"/><circle cx="100" cy="121" r="10" fill="white"/>',
  Shoes:
    '<path d="M24 65q27 25 56-7l43 36 47 13q16 6 7 23H27q-16-24-3-65"/><path d="M22 120h156" stroke="#fff" stroke-width="9"/><path d="M90 70 70 86m30-7L80 95m30-7-20 16" stroke="#f0eada" stroke-width="6"/>',
  "T-Shirt":
    '<path d="M76 21q25 28 48 0l57 30-19 34-20-10v73H58V75L38 85 19 51z"/>',
  Backpack:
    '<rect x="80" y="12" width="40" height="28" rx="12" fill="none" stroke="#303c45" stroke-width="7"/><rect x="46" y="25" width="108" height="126" rx="31"/><rect x="57" y="85" width="86" height="54" rx="16"/><path d="M66 99h68" stroke="white" stroke-width="2"/>',
  Racket:
    '<ellipse cx="100" cy="54" rx="34" ry="44" fill="none" stroke="url(#body)" stroke-width="9"/><path d="M100 96v61" stroke="#364358" stroke-width="10"/>',
};
const book =
  '<rect x="52" y="25" width="96" height="125" rx="5" fill="#fff" stroke="#526173"/><rect x="52" y="17" width="96" height="125" rx="5"/><path d="M63 17v125M77 48h56m-56 9h41" stroke="white" opacity=".7" stroke-width="3"/>';
export function art(kind, id = 0) {
  const color = [
    "#356a71",
    "#546780",
    "#c37744",
    "#698a80",
    "#495363",
    "#b65e50",
    "#8a83ac",
  ][id % 7];
  return (
    "data:image/svg+xml," +
    encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 176"><defs><linearGradient id="body" x2="1" y2=".4"><stop stop-color="#192b3c"/><stop offset=".38" stop-color="${color}"/><stop offset=".7" stop-color="${color}"/><stop offset="1" stop-color="#203044"/></linearGradient></defs><ellipse cx="100" cy="155" rx="60" ry="6" fill="#183344" opacity=".1"/><g fill="url(#body)" transform="rotate(-9 100 88)">${
        shapes[kind] || book
      }</g></svg>`
    )
  );
}
