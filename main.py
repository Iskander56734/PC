import asyncio
import hashlib
import json
import math
import random
import time
import urllib.parse
import urllib.request
import flet as ft
import flet.canvas as cv

# Вставь свои данные из Supabase -> Project Settings -> API
SUPABASE_URL = "https://nfcnyripxpipisgwnask.supabase.co/rest/v1/"
SUPABASE_KEY = "sb_publishable_eF-OQNVeq0QuyVayEADl5w_zgX2CiB0"

PARTS = {
    "CPU": [
        ("Intel Core i3-12100F", 0, 12, 1.0, 65),
        ("Intel Xeon E5-2670 v3", 250, 18, 1.4, 120),
        ("Intel Core i7-4790K", 450, 24, 1.5, 95),
        ("AMD Ryzen 5 3600", 750, 30, 1.2, 65),
        ("Intel Core i5-12400F", 1100, 38, 1.2, 75),
        ("AMD Ryzen 5 5600X", 1600, 46, 1.3, 85),
        ("Intel Core i5-13600K", 2400, 62, 1.9, 180),
        ("AMD Ryzen 5 7500F", 3100, 70, 1.3, 80),
        ("Intel Core i5-14600K", 4000, 82, 2.0, 185),
        ("AMD Ryzen 7 5800X3D", 5200, 98, 1.6, 105),
        ("Intel Core i7-14700K", 6800, 125, 2.5, 250),
        ("AMD Ryzen 7 7800X3D", 8500, 145, 1.5, 110),
        ("AMD Ryzen 7 9800X3D", 11500, 180, 1.7, 125),
        ("Intel Core i9-13900KS", 14500, 210, 3.1, 300),
        ("Intel Core i9-14900K", 17500, 240, 3.2, 310),
        ("Intel Core Ultra 9 285K", 21000, 275, 2.4, 240),
        ("AMD Ryzen 9 7950X", 25000, 310, 2.6, 230),
        ("AMD Ryzen 9 9950X3D", 32000, 380, 2.5, 220),
        ("AMD Threadripper 7980X", 55000, 620, 3.8, 350),
    ],
    "GPU": [
        ("GTX 1050 Ti 4GB", 0, 14, 0.9, 75),
        ("RX 580 8GB", 300, 28, 1.4, 185),
        ("GTX 1660 Super", 550, 36, 1.2, 125),
        ("GTX 1080 Ti 11GB", 950, 52, 1.8, 250),
        ("RTX 2060 Super 8GB", 1400, 62, 1.4, 175),
        ("RTX 3060 12GB", 2000, 76, 1.5, 170),
        ("RX 6700 XT 12GB", 2700, 90, 1.6, 230),
        ("RTX 4060 Ti 16GB", 3500, 108, 1.3, 165),
        ("RTX 3080 10GB", 4600, 135, 2.2, 320),
        ("RX 7800 XT 16GB", 5800, 158, 1.8, 260),
        ("RTX 4070 Ti Super", 7500, 190, 2.0, 285),
        ("RX 7900 XTX 24GB", 9500, 230, 2.4, 355),
        ("RX 9070 XT 16GB", 11500, 260, 2.1, 300),
        ("RTX 4080 Super", 14000, 300, 2.2, 320),
        ("RTX 5070 Ti 16GB", 17500, 345, 2.1, 300),
        ("RTX 3090 Ti 24GB", 21000, 390, 3.0, 450),
        ("RTX 5080 16GB", 26000, 460, 2.5, 360),
        ("RTX 4090 24GB", 34000, 560, 2.9, 450),
        ("RTX 5090 32GB", 50000, 780, 3.6, 575),
    ],
    "COOLER": [
        ("Боксовый кулер", 0, 1.0, 5),
        ("ID-Cooling SE-224-XTS", 220, 1.4, 8),
        ("DeepCool AK620", 550, 1.9, 12),
        ("Noctua NH-D15 G2", 1100, 2.5, 15),
        ("Arctic Liquid Freezer III 360", 2000, 3.3, 25),
        ("NZXT Kraken Elite 360", 3400, 4.1, 30),
        ("Кастомная водянка 2x360", 6000, 5.4, 45),
        ("Чиллер (Фреонка)", 11000, 7.5, 120),
        ("Жидкий азот (LN2)", 20000, 12.0, 10),
    ],
    "PSU": [
        ("Aerocool VX Plus 450W", 0, 450),
        ("DeepCool PK650D 650W", 450, 650),
        ("be quiet! Pure Power 850W", 1100, 850),
        ("MSI MPG A1000G 1000W", 2200, 1000),
        ("ASUS ROG Thor 1200W", 3800, 1200),
        ("Corsair AX1600i 1600W", 6500, 1600),
    ],
}

SLOT_LABELS = {
    "GPU": "Видеокарта",
    "CPU": "Процессор",
    "COOLER": "Охлаждение",
    "PSU": "Блок питания",
}

def hash_pass(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def get_condition_label(wear: float):
    if wear >= 85:
        return "С завода", "#10B981"
    elif wear >= 45:
        return "Потрёпанная", "#F59E0B"
    elif wear > 10:
        return "Изношена", "#F97316"
    else:
        return "Сломана!", "#EF4444"

def sb_request(endpoint: str, method: str = "GET", data=None, extra_headers=None):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/{endpoint}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("apikey", SUPABASE_KEY)
    req.add_header("Authorization", f"Bearer {SUPABASE_KEY}")
    if body:
        req.add_header("Content-Type", "application/json")
    if extra_headers:
        for k, v in extra_headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else True
    except Exception:
        return None

async def main(page: ft.Page):
    page.title = "PC Overclock & Market Online"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12151E"
    page.padding = 10
    page.adaptive = True
    page.window.width = 430
    page.window.height = 840

    default_inv = [
        {"uid": "init_cpu", "slot": "CPU", "idx": 0, "wear": 100.0},
        {"uid": "init_gpu", "slot": "GPU", "idx": 0, "wear": 100.0},
        {"uid": "init_cool", "slot": "COOLER", "idx": 0, "wear": 100.0},
        {"uid": "init_psu", "slot": "PSU", "idx": 0, "wear": 100.0},
    ]
    default_eq = {
        "CPU": "init_cpu",
        "GPU": "init_gpu",
        "COOLER": "init_cool",
        "PSU": "init_psu",
    }

    state = {
        "username": "",
        "password_hash": "",
        "money": 150.0,
        "inventory": default_inv,
        "equipped_uid": default_eq,
        "selected_slot": "GPU",
        "temp": 34.0,
        "psu_load": 0.35,
        "oc": 1.0,
        "exploded": False,
        "particles": [],
        "current_hash": 0.0,
        "market_lots": [],
        "leaderboard": [],
    }

    def get_eq_item(slot):
        uid = state["equipped_uid"].get(slot)
        for item in state["inventory"]:
            if item["uid"] == uid:
                return item
        return state["inventory"][0]

    def save_cloud_progress():
        if not state["username"] or not SUPABASE_URL or not SUPABASE_KEY:
            return
        payload = {
            "name": state["username"],
            "password": state["password_hash"],
            "money": int(state["money"]),
            "hash": int(state["current_hash"]),
            "save_data": {
                "inventory": state["inventory"],
                "equipped_uid": state["equipped_uid"],
            },
        }
        sb_request("leaders", "POST", payload, {"Prefer": "resolution=merge-duplicates"})

    # --- ЭКРАН ВХОДА И РЕГИСТРАЦИИ ---
    nick_input = ft.TextField(
        label="Игровой никнейм",
        hint_text="Минимум 3 символа",
        bgcolor="#1A202C",
        border_color="#38BDF8",
        border_radius=12,
        text_size=15,
    )
    pass_input = ft.TextField(
        label="Пароль",
        hint_text="Для входа с других устройств",
        password=True,
        can_reveal_password=True,
        bgcolor="#1A202C",
        border_color="#38BDF8",
        border_radius=12,
        text_size=15,
    )
    auth_status = ft.Text("", color="#EF4444", size=12, text_align=ft.TextAlign.CENTER)

    def handle_auth(is_register: bool):
        name = nick_input.value.strip()
        pwd = pass_input.value.strip()
        if len(name) < 3 or len(pwd) < 4:
            auth_status.color = "#EF4444"
            auth_status.value = "Ник от 3 символов, пароль от 4 символов!"
            page.update()
            return

        auth_status.color = "#38BDF8"
        auth_status.value = "Подключение к серверу..."
        page.update()

        pwd_h = hash_pass(pwd)
        encoded_name = urllib.parse.quote(name)
        existing = sb_request(f"leaders?name=eq.{encoded_name}&select=*")

        if is_register:
            if isinstance(existing, list) and len(existing) > 0:
                auth_status.color = "#EF4444"
                auth_status.value = "Этот ник уже занят! Нажми «Войти» или выбери другой."
                page.update()
                return
            state["username"] = name
            state["password_hash"] = pwd_h
            save_cloud_progress()
        else:
            if not isinstance(existing, list) or len(existing) == 0:
                auth_status.color = "#EF4444"
                auth_status.value = "Аккаунт не найден! Нажми «Регистрация»."
                page.update()
                return
            user_row = existing[0]
            if user_row.get("password") != pwd_h:
                auth_status.color = "#EF4444"
                auth_status.value = "Неверный пароль!"
                page.update()
                return
            state["username"] = name
            state["password_hash"] = pwd_h
            state["money"] = float(user_row.get("money", 150.0))
            saved = user_row.get("save_data")
            if isinstance(saved, dict):
                if saved.get("inventory"):
                    state["inventory"] = saved["inventory"]
                if saved.get("equipped_uid"):
                    state["equipped_uid"] = saved["equipped_uid"]

        txt_player_badge.value = f"👤 {name}"
        page.controls.clear()
        page.add(main_layout)
        rebuild_shop_and_inv()
        refresh_market()
        sync_leaderboard()
        page.update()

    reg_view = ft.Container(
        content=ft.Column(
            [
                ft.Text("⚡ PC OVERCLOCK ONLINE", size=24, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                ft.Text(
                    "Единый аккаунт: играй на ПК или телефоне, торгуй на общем рынке с реальными игроками!",
                    size=12,
                    color="#94A3B8",
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Divider(height=10, color="transparent"),
                nick_input,
                pass_input,
                auth_status,
                ft.Row(
                    [
                        ft.Button(
                            content=ft.Text("ВОЙТИ", weight=ft.FontWeight.BOLD),
                            height=46,
                            expand=True,
                            style=ft.ButtonStyle(bgcolor="#10B981", color="#FFFFFF", shape=ft.RoundedRectangleBorder(radius=12)),
                            on_click=lambda e: handle_auth(False),
                        ),
                        ft.Button(
                            content=ft.Text("РЕГИСТРАЦИЯ", weight=ft.FontWeight.BOLD),
                            height=46,
                            expand=True,
                            style=ft.ButtonStyle(bgcolor="#0284C7", color="#FFFFFF", shape=ft.RoundedRectangleBorder(radius=12)),
                            on_click=lambda e: handle_auth(True),
                        ),
                    ],
                    spacing=8,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        ),
        expand=True,
        padding=20,
    )

    # --- 3D-РЕНДЕР КОРПУСА ПК ИЗ BLENDER + ЭФФЕКТ ИСКР ---
    pc_image = ft.Image(
        src="pc_case.png",
        width=265,
        height=205,
        fit=ft.BoxFit.CONTAIN,
    )
    fx_canvas = cv.Canvas(width=275, height=215)

    pc_canvas = ft.Container(
        content=ft.Stack(
            [
                ft.Container(content=pc_image, width=275, height=215, alignment=ft.Alignment.CENTER),
                fx_canvas,
            ],
            width=275,
            height=215,
        ),
        width=275,
        height=215,
        border_radius=14,
        bgcolor="#161B26",
        border=ft.Border.all(1.5, "#38BDF8"),
        shadow=ft.BoxShadow(blur_radius=15, color="#2538BDF8"),
    )

    def render_pc():
        temp = state["temp"]
        exploded = state["exploded"]

        if exploded:
            pc_image.opacity = 0.35
            pc_canvas.border = ft.Border.all(1.5, "#475569")
            pc_canvas.shadow = None
        elif temp < 75:
            pc_image.opacity = 1.0
            pc_canvas.border = ft.Border.all(1.5, "#38BDF8")
            pc_canvas.shadow = ft.BoxShadow(blur_radius=14, color="#2538BDF8")
        elif temp < 92:
            pc_image.opacity = 1.0
            pc_canvas.border = ft.Border.all(1.5, "#F59E0B")
            pc_canvas.shadow = ft.BoxShadow(blur_radius=18, color="#45F59E0B")
        else:
            pc_image.opacity = 1.0
            pc_canvas.border = ft.Border.all(2, "#EF4444")
            pc_canvas.shadow = ft.BoxShadow(blur_radius=24, color="#70EF4444")

        shapes = []
        for p in state["particles"]:
            p_color = "#EF4444" if p[4] > 0.5 else "#FACC15"
            shapes.append(
                cv.Circle(p[0], p[1], p[5], paint=ft.Paint(color=p_color, style=ft.PaintingStyle.FILL))
            )
        fx_canvas.shapes = shapes

    def trigger_explosion(reason):
        state["exploded"] = True
        for slot in ("CPU", "GPU", "PSU"):
            item = get_eq_item(slot)
            item["wear"] = max(0.0, item["wear"] - random.uniform(35, 65))
        save_cloud_progress()
        for _ in range(55):
            state["particles"].append([
                137 + random.uniform(-45, 45),
                107 + random.uniform(-35, 35),
                random.uniform(-160, 160),
                random.uniform(-160, 160),
                random.uniform(0.6, 1.4),
                random.uniform(2, 5),
            ])

    # --- ИНДИКАТОРЫ СПРАВА ---
    temp_fill = ft.Container(width=12, height=30, bgcolor="#10B981", border_radius=6)
    txt_temp_val = ft.Text("34 °C", size=11, weight=ft.FontWeight.BOLD, color="#E2E8F0")
    psu_fill = ft.Container(width=12, height=45, bgcolor="#3B82F6", border_radius=6)
    txt_psu_val = ft.Text("35 %", size=11, weight=ft.FontWeight.BOLD, color="#E2E8F0")

    def make_gauge(title, fill_container, val_text):
        return ft.Column(
            [
                ft.Text(title, size=11, color="#94A3B8"),
                ft.Container(
                    content=fill_container,
                    width=12,
                    height=145,
                    bgcolor="#1E293B",
                    border_radius=6,
                    alignment=ft.Alignment.BOTTOM_CENTER,
                ),
                val_text,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
        )

    # --- СТАТИСТИКА ---
    txt_player_badge = ft.Text("👤 Игрок", size=12, color="#38BDF8", weight=ft.FontWeight.BOLD)
    txt_money = ft.Text("$150", size=16, weight=ft.FontWeight.BOLD, color="#F8FAFC")
    txt_hash = ft.Text("26 MH/s", size=16, weight=ft.FontWeight.BOLD, color="#F8FAFC")
    txt_income = ft.Text("+$0.4", size=16, weight=ft.FontWeight.BOLD, color="#10B981")

    def logout_user(e):
        save_cloud_progress()
        state["username"] = ""
        state["inventory"] = [dict(x) for x in default_inv]
        state["equipped_uid"] = dict(default_eq)
        state["money"] = 150.0
        page.controls.clear()
        page.add(reg_view)
        page.update()

    stats_bar = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        txt_player_badge,
                        ft.TextButton("Выйти", on_click=logout_user, style=ft.ButtonStyle(padding=0)),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row(
                    [
                        ft.Column([ft.Text("Баланс", size=10, color="#94A3B8"), txt_money], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
                        ft.Column([ft.Text("Хешрейт", size=10, color="#94A3B8"), txt_hash], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
                        ft.Column([ft.Text("Доход / сек", size=10, color="#94A3B8"), txt_income], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                ),
            ],
            spacing=2,
        ),
        padding=8,
        bgcolor="#181C28",
        border_radius=12,
        border=ft.Border.all(1, "#252B3B"),
    )

    # --- ВКЛАДКА 1: СБОРКА И РАЗГОН ---
    txt_oc_pct = ft.Text("100 %", size=13, weight=ft.FontWeight.BOLD, color="#E2E8F0")

    def on_oc_change(e):
        state["oc"] = round(e.control.value, 2)
        txt_oc_pct.value = f"{int(state['oc'] * 100)} %"
        page.update()

    slider_oc = ft.Slider(
        min=1.0, max=2.5, divisions=30, value=1.0,
        active_color="#93C5FD", inactive_color="#2A3142", thumb_color="#BFDBFE",
        on_change=on_oc_change, expand=True,
    )

    dd_slot = ft.Dropdown(
        value="GPU",
        options=[
            ft.dropdown.Option(key="GPU", text="Видеокарта"),
            ft.dropdown.Option(key="CPU", text="Процессор"),
            ft.dropdown.Option(key="COOLER", text="Охлаждение"),
            ft.dropdown.Option(key="PSU", text="Блок питания"),
        ],
        bgcolor="#1E2433", border_color="#2E3648", border_radius=10, text_size=12,
    )

    inv_col = ft.Column(spacing=6)
    shop_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)

    def repair_item(uid):
        for item in state["inventory"]:
            if item["uid"] == uid:
                base_price = PARTS[item["slot"]][item["idx"]][1]
                cost = max(25, int(base_price * 0.35))
                if state["money"] >= cost:
                    state["money"] -= cost
                    item["wear"] = 100.0
                    save_cloud_progress()
                    rebuild_shop_and_inv()
                break

    def equip_item(uid):
        for item in state["inventory"]:
            if item["uid"] == uid:
                state["equipped_uid"][item["slot"]] = uid
                save_cloud_progress()
                rebuild_shop_and_inv()
                break

    def list_on_market(uid):
        slot = state["selected_slot"]
        if state["equipped_uid"][slot] == uid:
            return
        for i, item in enumerate(state["inventory"]):
            if item["uid"] == uid:
                base_price = max(50, PARTS[slot][item["idx"]][1])
                sell_price = int(base_price * (0.3 + 0.5 * (item["wear"] / 100.0)))
                lot = {
                    "id": f"lot_{int(time.time())}_{random.randint(10, 99)}",
                    "seller": state["username"],
                    "slot": slot,
                    "idx": item["idx"],
                    "wear": round(item["wear"], 1),
                    "price": sell_price,
                }
                state["inventory"].pop(i)
                sb_request("market", "POST", lot)
                save_cloud_progress()
                rebuild_shop_and_inv()
                refresh_market()
                break

    def buy_new_part(slot, idx):
        price = PARTS[slot][idx][1]
        if state["money"] >= price:
            state["money"] -= price
            new_uid = f"item_{int(time.time() * 1000)}_{random.randint(10, 99)}"
            start_wear = 100.0 if random.random() > 0.12 else random.uniform(65.0, 82.0)
            state["inventory"].append({"uid": new_uid, "slot": slot, "idx": idx, "wear": start_wear})
            state["equipped_uid"][slot] = new_uid
            save_cloud_progress()
            rebuild_shop_and_inv()

    def rebuild_shop_and_inv():
        slot = state["selected_slot"]
        eq_uid = state["equipped_uid"][slot]

        my_cards = []
        for item in state["inventory"]:
            if item["slot"] != slot:
                continue
            part_name = PARTS[slot][item["idx"]][0]
            cond_text, cond_color = get_condition_label(item["wear"])
            is_eq = item["uid"] == eq_uid

            actions = []
            if not is_eq:
                actions.append(ft.TextButton("Надеть", on_click=lambda e, u=item["uid"]: equip_item(u)))
                actions.append(ft.TextButton("На рынок", on_click=lambda e, u=item["uid"]: list_on_market(u)))
            if item["wear"] < 95:
                rep_cost = max(25, int(PARTS[slot][item["idx"]][1] * 0.35))
                actions.append(ft.TextButton(f"Чинить (${rep_cost})", on_click=lambda e, u=item["uid"]: repair_item(u)))

            my_cards.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(f"{'✅ ' if is_eq else ''}{part_name}", size=12, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Состояние: {cond_text} ({int(item['wear'])}%)", size=11, color=cond_color),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Row(actions, spacing=0),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=8,
                    bgcolor="#1E2433" if is_eq else "#161B26",
                    border_radius=8,
                    border=ft.Border.all(1, "#38BDF8" if is_eq else "#252B3B"),
                )
            )
        inv_col.controls = my_cards

        new_btns = []
        for i, item in enumerate(PARTS[slot]):
            if item[1] == 0:
                continue
            new_btns.append(
                ft.Container(
                    content=ft.Text(f"{item[0]} (${item[1]})", size=11, color="#E2E8F0"),
                    bgcolor="#1A1F2C",
                    padding=ft.Padding.symmetric(vertical=8, horizontal=12),
                    border_radius=16,
                    border=ft.Border.all(1, "#2E3648"),
                    on_click=lambda e, s=slot, idx=i: buy_new_part(s, idx),
                )
            )
        shop_row.controls = new_btns

    def on_slot_change(e):
        state["selected_slot"] = dd_slot.value
        rebuild_shop_and_inv()
        page.update()

    dd_slot.on_select = on_slot_change

    btn_action = ft.Button(
        content=ft.Text("⚡ СТРЕСС-ТЕСТ (+$ Бонус / Износ)", weight=ft.FontWeight.BOLD, size=12),
        height=42,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10), bgcolor="#EA580C", color="#FFFFFF"),
    )

    def on_action_click(e):
        if state["exploded"]:
            repair_cost = 150
            if state["money"] >= repair_cost:
                state["money"] -= repair_cost
            else:
                state["money"] = 80.0
            for slot in ("CPU", "GPU", "PSU"):
                item = get_eq_item(slot)
                item["wear"] = max(40.0, item["wear"])
            state["exploded"] = False
            state["temp"] = 34.0
            state["oc"] = 1.0
            slider_oc.value = 1.0
            txt_oc_pct.value = "100 %"
            btn_action.content.value = "⚡ СТРЕСС-ТЕСТ (+$ Бонус / Износ)"
            btn_action.style.bgcolor = "#EA580C"
            save_cloud_progress()
            rebuild_shop_and_inv()
        else:
            state["temp"] += 15.0
            state["money"] += max(2.0, state["current_hash"] * 0.08)

    btn_action.on_click = on_action_click

    tab_build_content = ft.Column(
        [
            ft.Row(
                [pc_canvas, make_gauge("Темп.", temp_fill, txt_temp_val), make_gauge("БП", psu_fill, txt_psu_val)],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Row([ft.Text("Разгон:", size=12, color="#94A3B8"), slider_oc, txt_oc_pct]),
            dd_slot,
            ft.Text("Твой инвентарь (выбери, почини или продай на рынок):", size=11, color="#94A3B8"),
            inv_col,
            ft.Text("Магазин новых деталей (с завода):", size=11, color="#94A3B8"),
            shop_row,
            ft.Row([ft.Container(content=btn_action, expand=True)]),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=6,
        expand=True,
    )

    # --- ВКЛАДКА 2: ОНЛАЙН-РЫНОК И ТРЕЙДЫ ---
    market_list = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    def buy_market_lot(lot):
        if state["money"] >= lot["price"]:
            encoded_id = urllib.parse.quote(str(lot["id"]))
            res = sb_request(f"market?id=eq.{encoded_id}", "DELETE", extra_headers={"Prefer": "return=representation"})
            if not isinstance(res, list) or len(res) == 0:
                refresh_market()
                return

            state["money"] -= lot["price"]
            new_uid = f"mkt_{int(time.time() * 1000)}_{random.randint(10, 99)}"
            state["inventory"].append({
                "uid": new_uid,
                "slot": lot["slot"],
                "idx": lot["idx"],
                "wear": lot["wear"],
            })
            save_cloud_progress()
            refresh_market()
            rebuild_shop_and_inv()
            page.update()

    def refresh_market(e=None):
        remote = sb_request("market?select=*&order=created_at.desc", "GET")
        state["market_lots"] = remote if isinstance(remote, list) else []
        rebuild_market_ui()
        page.update()

    def rebuild_market_ui():
        cards = []
        if len(state["market_lots"]) == 0:
            cards.append(
                ft.Container(
                    content=ft.Text(
                        "На рынке пока пусто.\nСними любую деталь в разделе «Сборка» и нажми «На рынок», чтобы выставить её на продажу другим игрокам!",
                        size=12,
                        color="#94A3B8",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=20,
                    alignment=ft.Alignment.CENTER,
                )
            )
        for lot in state["market_lots"]:
            part_name = PARTS[lot["slot"]][lot["idx"]][0]
            cond_text, cond_color = get_condition_label(lot["wear"])
            is_mine = lot["seller"] == state["username"]

            cards.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(f"[{SLOT_LABELS[lot['slot']]}] {part_name}", size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Продавец: {lot['seller']}", size=11, color="#94A3B8"),
                                    ft.Text(f"Состояние: {cond_text} ({int(lot['wear'])}%)", size=11, color=cond_color),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Button(
                                content=ft.Text("Снять" if is_mine else f"Купить ${lot['price']}", size=12),
                                style=ft.ButtonStyle(bgcolor="#334155" if is_mine else "#10B981", color="#FFFFFF"),
                                on_click=lambda e, l=lot: buy_market_lot(l),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=10,
                    bgcolor="#181C28",
                    border_radius=10,
                    border=ft.Border.all(1, "#2E3648"),
                )
            )
        market_list.controls = cards

    tab_market_content = ft.Column(
        [
            ft.Row(
                [
                    ft.Text("🛒 Барахолка живых игроков", size=14, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.REFRESH, on_click=refresh_market),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Text("Скупай потрёпанные или сломанные карты других игроков дёшево, чини и майни!", size=11, color="#94A3B8"),
            market_list,
        ],
        expand=True,
    )

    # --- ВКЛАДКА 3: ОНЛАЙН ТАБЛИЦА ЛИДЕРОВ ---
    leaders_list = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO, expand=True)

    def sync_leaderboard(e=None):
        if state["username"]:
            save_cloud_progress()
            remote = sb_request("leaders?select=name,money,hash&order=money.desc&limit=50", "GET")
            if isinstance(remote, list):
                state["leaderboard"] = remote

        rows = []
        for idx, player in enumerate(state["leaderboard"], 1):
            medal = "🥇" if idx == 1 else ("🥈" if idx == 2 else ("🥉" if idx == 3 else f"#{idx}"))
            is_me = player["name"] == state["username"]
            rows.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Text(f"{medal} {player['name']}", size=13, weight=ft.FontWeight.BOLD, color="#38BDF8" if is_me else "#F8FAFC"),
                            ft.Text(f"${player['money']} ({player['hash']} MH/s)", size=12, color="#10B981"),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=10,
                    bgcolor="#1E293B" if is_me else "#181C28",
                    border_radius=8,
                )
            )
        leaders_list.controls = rows
        page.update()

    tab_leaders_content = ft.Column(
        [
            ft.Row(
                [
                    ft.Text("🏆 Топ реальных игроков", size=14, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.SYNC, on_click=sync_leaderboard),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            leaders_list,
        ],
        expand=True,
    )

    # --- НАВИГАЦИЯ ---
    body_container = ft.Container(content=tab_build_content, expand=True)

    def switch_tab(idx):
        if idx == 0:
            rebuild_shop_and_inv()
            body_container.content = tab_build_content
        elif idx == 1:
            refresh_market()
            body_container.content = tab_market_content
        elif idx == 2:
            sync_leaderboard()
            body_container.content = tab_leaders_content
        page.update()

    nav_bar = ft.Row(
        [
            ft.Button(content=ft.Text("🖥 Сборка", size=12), expand=True, on_click=lambda e: switch_tab(0)),
            ft.Button(content=ft.Text("🛒 Рынок", size=12), expand=True, on_click=lambda e: switch_tab(1)),
            ft.Button(content=ft.Text("🏆 Топ", size=12), expand=True, on_click=lambda e: switch_tab(2)),
        ],
        spacing=6,
    )

    main_layout = ft.Column(
        [
            stats_bar,
            body_container,
            nav_bar,
        ],
        expand=True,
        spacing=6,
    )

    page.add(reg_view)

    # --- ИГРОВОЙ ЦИКЛ ---
    dt = 0.05
    sync_timer = 0.0
    while True:
        if state["username"]:
            cpu_item = get_eq_item("CPU")
            gpu_item = get_eq_item("GPU")
            cool_item = get_eq_item("COOLER")
            psu_item = get_eq_item("PSU")

            cpu = PARTS["CPU"][cpu_item["idx"]]
            gpu = PARTS["GPU"][gpu_item["idx"]]
            cooler = PARTS["COOLER"][cool_item["idx"]]
            psu = PARTS["PSU"][psu_item["idx"]]

            if not state["exploded"]:
                cpu_eff = 0.0 if cpu_item["wear"] <= 10 else (0.85 if cpu_item["wear"] < 50 else 1.0)
                gpu_eff = 0.0 if gpu_item["wear"] <= 10 else (0.85 if gpu_item["wear"] < 50 else 1.0)

                total_hash = (cpu[2] * cpu_eff + gpu[2] * gpu_eff) * (state["oc"] ** 1.45)
                state["current_hash"] = total_hash

                income = total_hash * 0.015
                state["money"] += income * dt

                watts = (cpu[4] + gpu[4]) * (state["oc"] ** 1.8) + cooler[3] + 45
                psu_cap = psu[2] * (0.75 if psu_item["wear"] < 50 else 1.0)
                state["psu_load"] = watts / max(100, psu_cap)

                wear_heat_mult = 1.25 if (cpu_item["wear"] < 50 or gpu_item["wear"] < 50) else 1.0
                heat_gen = (cpu[3] + gpu[3]) * (state["oc"] ** 2.1) * 8.2 * wear_heat_mult
                heat_diss = (state["temp"] - 28.0) * cooler[2] * 0.45
                state["temp"] = max(28.0, state["temp"] + (heat_gen - heat_diss) * dt)

                wear_rate = 0.015 * (state["oc"] ** 2.5) * dt
                cpu_item["wear"] = max(0.0, cpu_item["wear"] - wear_rate)
                gpu_item["wear"] = max(0.0, gpu_item["wear"] - wear_rate * 1.2)

                if (state["temp"] > 84 or state["psu_load"] > 0.95) and random.random() < 0.4:
                    state["particles"].append([
                        random.uniform(50, 210),
                        random.uniform(45, 175),
                        random.uniform(-35, 35),
                        random.uniform(-60, -20),
                        0.8,
                        random.uniform(1.5, 3.0),
                    ])

                if state["temp"] >= 105.0 or state["psu_load"] >= 1.15:
                    reason = "ПЕРЕГРЕВ" if state["temp"] >= 105.0 else "СГОРЕЛ БП"
                    trigger_explosion(reason)
                    btn_action.content.value = f"💥 {reason}! Восстановить ($150)"
                    btn_action.style.bgcolor = "#DC2626"
            else:
                state["temp"] = max(28.0, state["temp"] - 12 * dt)
                state["psu_load"] = 0.0
                total_hash = 0.0
                income = 0.0

            for p in state["particles"][:]:
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                p[4] -= dt * 1.4
                if p[4] <= 0:
                    state["particles"].remove(p)

            txt_money.value = f"${int(state['money'])}"
            txt_hash.value = f"{int(total_hash)} MH/s"
            txt_income.value = f"+${income:.2f}"

            temp_ratio = min(1.0, max(0.05, (state["temp"] - 25) / 80.0))
            temp_fill.height = int(145 * temp_ratio)
            temp_fill.bgcolor = "#10B981" if state["temp"] < 75 else ("#F59E0B" if state["temp"] < 92 else "#EF4444")
            txt_temp_val.value = f"{int(state['temp'])} °C"

            psu_ratio = min(1.0, max(0.05, state["psu_load"]))
            psu_fill.height = int(145 * psu_ratio)
            psu_fill.bgcolor = "#3B82F6" if state["psu_load"] < 0.85 else ("#F59E0B" if state["psu_load"] <= 1.0 else "#EF4444")
            txt_psu_val.value = f"{int(state['psu_load'] * 100)} %"

            render_pc()
            page.update()

            sync_timer += dt
            if sync_timer >= 15.0:
                sync_timer = 0.0
                save_cloud_progress()

        await asyncio.sleep(dt)

ft.run(main, assets_dir="assets")
