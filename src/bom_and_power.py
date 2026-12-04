"""Verified Indian-seller BOMs (Core < INR 25,000 & Variant B < INR 15,000), running costs, and 5-day cloudy power budget."""

import pandas as pd
from .config import PRICE_CHECK_DATE

CORE_BOM = [
    # Bridge Node
    ("Bridge Sensor", "DFRobot A02YYUW IP67 Waterproof Ultrasonic Sensor (3-450cm, UART)", 1, 1994, "Robocraze", "https://robocraze.com/products/dfrobot-a02yyuw-waterproof-ultrasonic-distance-sensor"),
    ("Bridge MCU", "ESP32 38-Pin WiFi + BLE NodeMCU Development Board", 1, 455, "Robocraze", "https://robocraze.com/products/esp32-development-board"),
    ("Bridge 4G Modem", "ADIY SIM A7670C 4G LTE GSM Breakout Board", 1, 1349, "Robocraze", "https://robocraze.com/products/a7670c-gsm-4g-breakout-board-adiy"),
    ("Bridge Antenna", "4G SMA High-Gain External Antenna (2G/3G/4G)", 1, 122, "Robocraze", "https://robocraze.com/products/4g-sma-antenna-with-2g-3g-4g-support"),
    ("Solar Array", "Loom Solar 10 Wp 12V PV Module (2x parallel = 20 Wp)", 2, 999, "Loom Solar", "https://www.loomsolar.com/products/loom-10-watt-12-v-solar-panel"),
    ("Charge Controller", "10A Smart Solar Charge Controller (12V/24V)", 1, 332, "Quartz Components", "https://quartzcomponents.com/products/10a-smart-solar-charge-controller-with-timer-and-usb-mobile-charger-socket"),
    ("Battery Pack", "WATTNINE 12V 10Ah Lithium Battery Pack w/ BMS (120 Wh)", 1, 2547, "Quartz Components", "https://quartzcomponents.com/products/12v-10ah-rechargeable-lithium-battery-with-warranty-includes-bms-for-agricultural-industial-and-commercial-application"),
    ("DC-DC Buck", "SmartElex MP1584 3A Adjustable Buck Converter (12V->5V)", 2, 105, "Robocraze", "https://robocraze.com/products/smartelex-mini-mp1584-3a-adjustable-step-down-dc-dc-buck-converter-module"),
    ("Enclosures", "IP65 Waterproof ABS Plastic Junction Box (240x120x75 mm)", 2, 455, "Quartz Components", "https://quartzcomponents.com/products/ip65-waterproof-abs-plastic-junction-box-240x120x75-mm-with-mounting-holes"),
    ("Cable Glands", "PG13.5 Waterproof Nylon Cable Gland (IP68, DIA-20mm)", 8, 9, "Quartz Components", "https://quartzcomponents.com/products/pvc-glane-pg-13-5-dia-20mm"),
    # Bridge Signaling & Barriers (Both Ends)
    ("Caution Signboard", "MAX7219 8x8 LED Dot Matrix Module (4x cascaded = 32x8 board)", 4, 135, "Robocraze", "https://robocraze.com/products/max7219-8x8-led-dot-matrix-display-module-for-arduino"),
    ("Red Beacons", "WS2812 64-Bit High-Intensity LED Matrix (Red strobe head, both ends)", 2, 165, "Robocraze", "https://robocraze.com/products/ws2812-64-bit-rgb-led-matrix"),
    ("Warning Sirens", "DC 12V Wired 120dB Mini Horn Siren (both bridge ends)", 2, 160, "Quartz Components", "https://quartzcomponents.com/products/dc-5v-to-12v-wired-120db-mini-horn-siren-home-security-sound-alarm-system-speaker-buzzer"),
    ("Relay Drivers", "4-Channel 5V Opto-Isolated Relay Board (both bridge ends)", 2, 172, "Robocraze", "https://robocraze.com/products/4-channel-5v-relay-board"),
    ("Barrier Motors", "Johnson DC Geared Motor 12V 100 RPM Grade-A (both ends)", 2, 539, "Robocraze", "https://robocraze.com/products/johnson-dc-geared-motor-12v-100-rpm-grade-a"),
    ("Limit Switches", "ME-8108 Rotary Roller Lever Limit Switch (open/close stops)", 4, 149, "Robocraze", "https://robocraze.com/products/me-8108-rotary-adjustable-roller-lever-arm-ac-limit-switch"),
    ("Motor Mounts", "L-Clamp Steel Mounting Bracket for Geared Motor", 2, 12, "Robocraze", "https://robocraze.com/products/l-clamp-for-mounting-geared-motor"),
    # Upstream Gauge Node (Mains-powered + good 4G signal)
    ("Upstream Sensor", "Waterproof Ultrasonic Sensor (JSN-SR04T Probe Type)", 1, 345, "Robocraze", "https://robocraze.com/products/waterproof-ultrasonic-sensor"),
    ("Upstream MCU", "ESP32 30-Pin Development Board (CP2102)", 1, 449, "Robocraze", "https://robocraze.com/products/nodemcu-32-wifi-bluetooth-esp32-development-board30-pin"),
    ("Upstream 4G", "SIMA7670C 4G LTE GSM Development Board V1.1", 1, 1389, "Robocraze", "https://robocraze.com/products/sima7670c-4g-lte-gsm-development-board-lm39302-v1-1"),
    ("Upstream PSU & Box", "Hi-Link 3.3V/5V Mains Module + IP65 Enclosure (90x90x60mm)", 1, 717, "Robocraze / Quartz", "https://quartzcomponents.com/products/plastic-enclosure-90x90x60-mm-for-adapters-led-drivers-general-purpose-housing"),
    # Connectivity, Cables & Civil Installation
    ("SIM & 1-Yr Data", "Airtel 365-Day Annual Plan (30GB/yr + SMS, Bridge + Upstream SIMs)", 2, 2249, "Airtel India", "https://www.airtel.in/prepaid-recharge/"),
    ("Cables & Sealant", "RTV Solar Silicone (INR 439) + 12AWG Wire 2m (INR 382) + Terminal Blocks & Loom", 1, 1017, "Quartz / Robocraze", "https://quartzcomponents.com/products/rtv-sl-1000-solar-silicone-sealant-ul-certified"),
    ("Installation", "Local GI cantilever pier mount, PVC boom poles, conduit & grouting (est.)", 1, 2500, "Local Contractor (Assumed)", "N/A (Site fabrication)"),
]

VARIANT_B_BOM = [
    ("Bridge Sensor", "Waterproof Ultrasonic Sensor (JSN-SR04T Separate Probe)", 1, 345, "Robocraze", "https://robocraze.com/products/waterproof-ultrasonic-sensor"),
    ("Bridge MCU", "ESP32 38-Pin WiFi + BLE NodeMCU Development Board", 1, 455, "Robocraze", "https://robocraze.com/products/esp32-development-board"),
    ("Bridge 2G/GPRS", "SIM800L GSM GPRS Module w/ Antenna (fallback 2G where active)", 1, 389, "Robocraze", "https://robocraze.com/products/sim800l-gsm-gprs-module"),
    ("Solar Array", "Loom Solar 10 Wp 12V PV Module", 1, 999, "Loom Solar", "https://www.loomsolar.com/products/loom-10-watt-12-v-solar-panel"),
    ("Charge Controller", "10A Smart Solar Charge Controller (12V/24V)", 1, 332, "Quartz Components", "https://quartzcomponents.com/products/10a-smart-solar-charge-controller-with-timer-and-usb-mobile-charger-socket"),
    ("Battery Pack", "WATTNINE 12V 5Ah Lithium Battery Pack w/ BMS (60 Wh)", 1, 1535, "Quartz Components", "https://quartzcomponents.com/products/12v-5ah-li-ion-3c-battery-pack-with-1-year-warranty"),
    ("DC-DC Buck", "SmartElex MP1584 3A Buck Converter", 2, 105, "Robocraze", "https://robocraze.com/products/smartelex-mini-mp1584-3a-adjustable-step-down-dc-dc-buck-converter-module"),
    ("Enclosure & Glands", "IP65 Waterproof ABS Junction Box (240x120x75 mm) + 6x PG13.5 Glands", 1, 509, "Quartz Components", "https://quartzcomponents.com/products/ip65-waterproof-abs-plastic-junction-box-240x120x75-mm-with-mounting-holes"),
    ("Signage & Lights", "2x MAX7219 LED Matrix + 2x WS2812 Red Beacon + 2x 12V Siren + 2x 5V Relay", 1, 1004, "Robocraze / Quartz", "https://robocraze.com/products/max7219-8x8-led-dot-matrix-display-module-for-arduino"),
    ("Manual Barrier + Lock", "2x 12V Solenoid Drop-Pin Barrier Latches + Reflective Swing Gates", 2, 156, "Robocraze", "https://robocraze.com/products/push-pull-metal-dc-12v-solenoid-electromagnet-tds-kn07-a-50"),
    ("Upstream Node", "JSN-SR04T (INR 345) + ESP32 30-pin (INR 449) + SIM800L (INR 389) + Hi-Link + Box", 1, 1900, "Robocraze / Quartz", "https://robocraze.com/products/sim800l-gsm-gprs-module"),
    ("SIM & 1-Yr Data", "Airtel 365-Day Annual Plan (1 Bridge SIM + 1 M2M Upstream SIM est.)", 1, 2999, "Airtel India", "https://www.airtel.in/prepaid-recharge/"),
    ("Cables & Mounting", "RTV Silicone + Silicone Wire + GI Clamps & Swing-Arm Poles (local est.)", 1, 1650, "Quartz / Local", "https://quartzcomponents.com/products/rtv-sl-1000-solar-silicone-sealant-ul-certified"),
]


def build_bom_dataframe(items: list) -> pd.DataFrame:
    """Return itemized BOM DataFrame with verified check date and line totals."""
    rows = []
    for cat, name, qty, unit_inr, seller, url in items:
        rows.append({
            "Category": cat,
            "Part Description": name,
            "Qty": qty,
            "Unit Price (INR)": unit_inr,
            "Total (INR)": qty * unit_inr,
            "Indian Seller": seller,
            "Product URL": url,
            "Price Checked": PRICE_CHECK_DATE,
        })
    return pd.DataFrame(rows)


def compute_power_budget() -> dict:
    """Compute daily energy consumption and 5-day cloudy monsoon solar/battery sizing."""
    loads = [
        {"Component": "ESP32-WROOM-32 (deep sleep + 96x 10s wakeups)", "Power_W": 0.0625, "Hours_per_day": 24.0, "Energy_Wh_day": 1.50},
        {"Component": "DFRobot A02YYUW Ultrasonic (15-min burst / standby)", "Power_W": 0.10, "Hours_per_day": 5.0, "Energy_Wh_day": 0.50},
        {"Component": "SIM A7670C 4G LTE (96x 20s TX bursts/day)", "Power_W": 2.50, "Hours_per_day": 0.60, "Energy_Wh_day": 1.50},
        {"Component": "Solar Charge Controller + Buck Quiescent (15 mA @ 12V)", "Power_W": 0.18, "Hours_per_day": 24.0, "Energy_Wh_day": 4.32},
    ]
    base_wh_day = sum(x["Energy_Wh_day"] for x in loads)
    design_wh_day = round(base_wh_day * 1.10, 2)  # +10% wiring & conversion margin -> 8.60 Wh/day

    # 5 cloudy days standby + 1 full 12h storm/Level-3 closure event
    storm_event_wh = 35.0  # Caution signboard (1.2W*12h) + 2x Red beacons (1.5W*8h) + 2x Sirens + Barrier motors
    required_usable_wh = round(5.0 * design_wh_day + storm_event_wh, 2)

    battery_nominal_wh = 12.0 * 10.0  # 12V 10Ah Lithium pack = 120 Wh
    battery_usable_wh = round(battery_nominal_wh * 0.85, 2)  # 85% DoD = 102 Wh
    cloudy_autonomy_days = round((battery_usable_wh - storm_event_wh) / design_wh_day, 2)

    panel_wp = 20.0  # 2x 10W Loom Solar
    overcast_psh = 1.2
    clear_psh = 4.5
    derate = 0.75
    gen_overcast_wh = round(panel_wp * overcast_psh * derate, 2)
    gen_clear_wh = round(panel_wp * clear_psh * derate, 2)

    return {
        "loads": pd.DataFrame(loads),
        "base_wh_day": round(base_wh_day, 2),
        "design_wh_day": design_wh_day,
        "storm_event_wh": storm_event_wh,
        "required_usable_wh_5days": required_usable_wh,
        "battery_nominal_wh": battery_nominal_wh,
        "battery_usable_wh": battery_usable_wh,
        "cloudy_days_with_storm": cloudy_autonomy_days,
        "panel_wp": panel_wp,
        "gen_overcast_wh_day": gen_overcast_wh,
        "gen_clear_wh_day": gen_clear_wh,
        "annual_running_cost_inr": 4498 + 1500,  # 2x Airtel annual plans + annual cleaning/desiccant/calibration visit
    }
