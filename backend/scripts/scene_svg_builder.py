from __future__ import annotations

from pathlib import Path


SCENES: dict[str, dict[str, str]] = {
    "p1_office_laptop": {
        "title": "Office Desk & Presentation Review",
        "bg": "#EFF6FF",
        "accent": "#2563EB",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#F1F5F9"/>
  <rect x="40" y="30" width="220" height="140" rx="8" fill="#FFFFFF" stroke="#94A3B8" stroke-width="3"/>
  <polyline points="65,135 110,95 155,115 220,60" fill="none" stroke="#2563EB" stroke-width="5" stroke-linecap="round"/>
  <rect x="330" y="35" width="250" height="155" rx="6" fill="#DBEAFE" stroke="#64748B" stroke-width="3"/>
  <line x1="455" y1="35" x2="455" y2="190" stroke="#64748B" stroke-width="2"/>
  <rect x="90" y="255" width="460" height="24" rx="4" fill="#92400E"/>
  <rect x="115" y="279" width="20" height="95" fill="#78350F"/>
  <rect x="505" y="279" width="20" height="95" fill="#78350F"/>
  <!-- Woman seated typing on laptop -->
  <circle cx="250" cy="175" r="28" fill="#FDBA74"/>
  <path d="M222 170 Q250 135 278 170" fill="#1E293B"/>
  <path d="M210 255 L220 205 L280 205 L292 255 Z" fill="#1D4ED8"/>
  <!-- Laptop open on desk -->
  <polygon points="310,255 390,255 415,205 335,205" fill="#334155"/>
  <rect x="295" y="250" width="110" height="8" rx="3" fill="#475569"/>
  <!-- Coffee mug and notepad -->
  <rect x="455" y="232" width="26" height="23" rx="3" fill="#FFFFFF" stroke="#475569" stroke-width="2"/>
  <rect x="140" y="246" width="60" height="9" fill="#FEF08A" stroke="#CA8A04" stroke-width="1.5"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Part 1 Scene: A woman is typing on a laptop at an office desk</text>
</svg>""",
    },
    "p1_conference_meeting": {
        "title": "Conference Room Discussion",
        "bg": "#F8FAFC",
        "accent": "#0F766E",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#F8FAFC"/>
  <rect x="170" y="30" width="300" height="145" rx="6" fill="#FFFFFF" stroke="#475569" stroke-width="4"/>
  <rect x="195" y="55" width="75" height="95" fill="#BFDBFE"/>
  <rect x="285" y="75" width="75" height="75" fill="#60A5FA"/>
  <rect x="375" y="45" width="75" height="105" fill="#2563EB"/>
  <!-- Presenter pointing at board -->
  <circle cx="130" cy="145" r="24" fill="#FED7AA"/>
  <rect x="108" y="172" width="46" height="90" rx="8" fill="#0F766E"/>
  <line x1="154" y1="185" x2="215" y2="120" stroke="#FED7AA" stroke-width="10" stroke-linecap="round"/>
  <!-- Conference table & 2 seated listeners -->
  <ellipse cx="360" cy="285" rx="190" ry="38" fill="#B45309"/>
  <circle cx="310" cy="215" r="22" fill="#FDBA74"/>
  <rect x="288" y="238" width="44" height="45" rx="6" fill="#334155"/>
  <circle cx="430" cy="215" r="22" fill="#FDBA74"/>
  <rect x="408" y="238" width="44" height="45" rx="6" fill="#1E40AF"/>
  <!-- Documents on table -->
  <rect x="330" y="272" width="45" height="22" fill="#FFFFFF" stroke="#94A3B8"/>
  <rect x="395" y="272" width="45" height="22" fill="#FFFFFF" stroke="#94A3B8"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Part 1 Scene: Presenter pointing at a chart during a meeting</text>
</svg>""",
    },
    "p1_warehouse_boxes": {
        "title": "Warehouse Inventory & Cart",
        "bg": "#FFFBEB",
        "accent": "#D97706",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#FEF3C7"/>
  <!-- Shelving unit -->
  <rect x="380" y="40" width="210" height="300" fill="none" stroke="#475569" stroke-width="6"/>
  <line x1="380" y1="140" x2="590" y2="140" stroke="#475569" stroke-width="6"/>
  <line x1="380" y1="240" x2="590" y2="240" stroke="#475569" stroke-width="6"/>
  <rect x="395" y="75" width="70" height="62" fill="#D97706" stroke="#92400E" stroke-width="2"/>
  <rect x="480" y="85" width="85" height="52" fill="#F59E0B" stroke="#92400E" stroke-width="2"/>
  <rect x="400" y="175" width="90" height="62" fill="#B45309" stroke="#78350F" stroke-width="2"/>
  <!-- Worker pushing hand cart with stacked boxes -->
  <circle cx="145" cy="145" r="24" fill="#FDBA74"/>
  <path d="M120 140 Q145 110 170 140 Z" fill="#FACC15"/>
  <rect x="122" y="172" width="48" height="92" rx="6" fill="#EA580C"/>
  <rect x="125" y="264" width="18" height="80" fill="#1E293B"/>
  <rect x="150" y="264" width="18" height="80" fill="#1E293B"/>
  <!-- Hand cart -->
  <rect x="210" y="295" width="120" height="14" fill="#334155"/>
  <line x1="210" y1="190" x2="210" y2="295" stroke="#334155" stroke-width="8"/>
  <circle cx="225" cy="325" r="16" fill="#0F172A"/>
  <circle cx="315" cy="325" r="16" fill="#0F172A"/>
  <rect x="225" y="235" width="85" height="58" fill="#D97706" stroke="#78350F" stroke-width="2"/>
  <rect x="235" y="185" width="65" height="48" fill="#F59E0B" stroke="#78350F" stroke-width="2"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Part 1 Scene: Worker pushing boxes stacked on a hand cart</text>
</svg>""",
    },
    "p1_outdoor_cafe": {
        "title": "Outdoor Cafe Patio",
        "bg": "#ECFDF5",
        "accent": "#059669",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="270" fill="#BAE6FD"/>
  <rect y="270" width="640" height="130" fill="#CBD5E1"/>
  <!-- Cafe awning -->
  <polygon points="40,70 590,70 610,125 20,125" fill="#059669"/>
  <rect x="55" y="125" width="520" height="145" fill="#FEF9C3" stroke="#64748B" stroke-width="3"/>
  <!-- Patio tables & umbrellas -->
  <line x1="180" y1="160" x2="180" y2="320" stroke="#475569" stroke-width="6"/>
  <polygon points="90,165 270,165 180,115" fill="#EF4444"/>
  <rect x="130" y="255" width="100" height="12" rx="4" fill="#78350F"/>
  <rect x="95" y="270" width="32" height="55" fill="#334155"/>
  <rect x="232" y="270" width="32" height="55" fill="#334155"/>
  <!-- Empty chairs & potted plants -->
  <line x1="440" y1="160" x2="440" y2="320" stroke="#475569" stroke-width="6"/>
  <polygon points="350,165 530,165 440,115" fill="#F59E0B"/>
  <rect x="390" y="255" width="100" height="12" rx="4" fill="#78350F"/>
  <!-- Potted tree -->
  <rect x="545" y="255" width="44" height="45" fill="#9A3412"/>
  <circle cx="567" cy="220" r="34" fill="#16A34A"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Part 1 Scene: Empty patio tables under umbrellas outside a cafe</text>
</svg>""",
    },
    "p1_train_station": {
        "title": "Train Platform & Passengers",
        "bg": "#F1F5F9",
        "accent": "#1E40AF",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#E2E8F0"/>
  <rect x="0" y="275" width="640" height="125" fill="#94A3B8"/>
  <rect x="0" y="275" width="640" height="10" fill="#FACC15"/>
  <!-- Train stopped at platform -->
  <rect x="280" y="105" width="360" height="170" rx="14" fill="#1D4ED8"/>
  <rect x="310" y="135" width="85" height="65" rx="6" fill="#DBEAFE"/>
  <rect x="420" y="135" width="85" height="65" rx="6" fill="#DBEAFE"/>
  <rect x="530" y="135" width="85" height="65" rx="6" fill="#DBEAFE"/>
  <!-- Passenger carrying suitcase -->
  <circle cx="135" cy="175" r="20" fill="#FDBA74"/>
  <rect x="115" y="198" width="40" height="72" rx="6" fill="#0F172A"/>
  <rect x="118" y="270" width="14" height="58" fill="#334155"/>
  <rect x="138" y="270" width="14" height="58" fill="#334155"/>
  <!-- Suitcase -->
  <rect x="172" y="255" width="44" height="58" rx="6" fill="#B91C1C"/>
  <line x1="194" y1="230" x2="194" y2="255" stroke="#1E293B" stroke-width="5"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#1E293B">TOEIC Part 1 Scene: Passenger walking with luggage along a train platform</text>
</svg>""",
    },
    "p1_library_books": {
        "title": "Library Bookshelves & Reading",
        "bg": "#F5F3FF",
        "accent": "#6D28D9",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#FAF5FF"/>
  <!-- Bookshelf -->
  <rect x="40" y="35" width="220" height="290" fill="#78350F"/>
  <rect x="55" y="55" width="190" height="75" fill="#FEF3C7"/>
  <rect x="55" y="145" width="190" height="75" fill="#FEF3C7"/>
  <rect x="55" y="235" width="190" height="75" fill="#FEF3C7"/>
  <rect x="65" y="65" width="18" height="65" fill="#DC2626"/>
  <rect x="86" y="70" width="20" height="60" fill="#2563EB"/>
  <rect x="110" y="62" width="18" height="68" fill="#059669"/>
  <rect x="132" y="75" width="22" height="55" fill="#D97706"/>
  <rect x="65" y="155" width="22" height="65" fill="#7C3AED"/>
  <rect x="92" y="160" width="18" height="60" fill="#0D9488"/>
  <!-- Man reading standing near table -->
  <circle cx="430" cy="145" r="24" fill="#FED7AA"/>
  <rect x="405" y="172" width="50" height="90" rx="8" fill="#4338CA"/>
  <rect x="330" y="255" width="240" height="18" fill="#92400E"/>
  <polygon points="395,250 430,242 465,250 465,220 430,214 395,220" fill="#FFFFFF" stroke="#64748B" stroke-width="2"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Part 1 Scene: A man is reading an open book beside a bookshelf</text>
</svg>""",
    },
    "spk_team_office": {
        "title": "Speaking Q3-4: Office Collaboration",
        "bg": "#F0FDF4",
        "accent": "#15803D",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#F0FDF4"/>
  <rect x="40" y="40" width="560" height="220" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="3"/>
  <rect x="230" y="65" width="180" height="110" rx="6" fill="#DCFCE7" stroke="#16A34A" stroke-width="3"/>
  <text x="260" y="125" font-family="sans-serif" font-size="22" font-weight="bold" fill="#166534">Q3 PLAN</text>
  <!-- 3 colleagues around desk -->
  <circle cx="170" cy="210" r="24" fill="#FDBA74"/>
  <rect x="148" y="236" width="44" height="65" rx="6" fill="#2563EB"/>
  <circle cx="320" cy="200" r="24" fill="#FED7AA"/>
  <rect x="298" y="226" width="44" height="75" rx="6" fill="#0F766E"/>
  <circle cx="470" cy="210" r="24" fill="#FDBA74"/>
  <rect x="448" y="236" width="44" height="65" rx="6" fill="#7C3AED"/>
  <rect x="120" y="295" width="400" height="22" rx="6" fill="#92400E"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Speaking Picture: Three colleagues reviewing Q3 plan around a desk</text>
</svg>""",
    },
    "spk_airport_lobby": {
        "title": "Speaking Q3-4: Airport Check-in Counter",
        "bg": "#EFF6FF",
        "accent": "#1D4ED8",
        "svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect width="640" height="400" fill="#EFF6FF"/>
  <rect x="180" y="40" width="280" height="58" rx="8" fill="#1E3A8A"/>
  <text x="220" y="77" font-family="sans-serif" font-size="22" font-weight="bold" fill="#FACC15">CHECK-IN COUNTER 4</text>
  <rect x="110" y="245" width="420" height="70" rx="6" fill="#64748B"/>
  <!-- Staff behind counter -->
  <circle cx="320" cy="180" r="22" fill="#FED7AA"/>
  <rect x="296" y="205" width="48" height="40" fill="#1D4ED8"/>
  <!-- Traveler in front holding boarding pass -->
  <circle cx="195" cy="195" r="22" fill="#FDBA74"/>
  <rect x="172" y="220" width="46" height="90" rx="6" fill="#DC2626"/>
  <rect x="130" y="275" width="36" height="56" rx="5" fill="#0F172A"/>
  <text x="20" y="388" font-family="sans-serif" font-size="13" fill="#475569">TOEIC Speaking Picture: Traveler checking in with staff at an airport counter</text>
</svg>""",
    },
}


def generate_all_scene_svgs(out_dir: Path) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}
    for key, info in SCENES.items():
        svg_path = out_dir / f"{key}.svg"
        svg_path.write_text(info["svg"].strip(), encoding="utf-8")
        paths[key] = f"/media/images/{key}.svg"
    return paths
