import asyncio
import hashlib
import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import flet as ft

SUPABASE_URL = "https://" + "nfcnyripxpipisgwnask" + ".supabase.co"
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

SLOT_LABELS = {"GPU": "Видеокарта", "CPU": "Процессор", "COOLER": "Охлаждение", "PSU": "Блок питания"}


def hash_pass(pwd: str) -> str:
    return hashlib.sha256(pwd.encode("utf-8")).hexdigest()


def get_cond(wear: float):
    if wear >= 85:
        return "С завода", "#10B981"
    if wear >= 45:
        return "Потрёпанная", "#F59E0B"
    if wear > 10:
        return "Изношена", "#F97316"
    return "Сломана!", "#EF4444"


def sb_req(endpoint: str, method: str = "GET", data=None, headers=None):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return {"_error": "Вставь SUPABASE_KEY в код!"}
    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/{endpoint}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("apikey", SUPABASE_KEY)
    req.add_header("Authorization", f"Bearer {SUPABASE_KEY}")
    if body:
        req.add_header("Content-Type", "application/json")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else []
    except urllib.error.HTTPError as e:
        return {"_error": f"Ошибка БД ({e.code}): {e.read().decode('utf-8', errors='ignore')}"}
    except Exception as e:
        return {"_error": f"Нет сети: {e}"}


async def main(page: ft.Page):
    page.title = "PC-Simulator"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12151E"
    page.padding = 10
    page.adaptive = True
    page.window.width = 430
    page.window.height = 840

    def def_inv():
        return [
            {"uid": "c0", "slot": "CPU", "idx": 0, "wear": 100.0},
            {"uid": "g0", "slot": "GPU", "idx": 0, "wear": 100.0},
            {"uid": "o0", "slot": "COOLER", "idx": 0, "wear": 100.0},
            {"uid": "p0", "slot": "PSU", "idx": 0, "wear": 100.0},
        ]

    state = {
        "user": "", "pwd": "", "money": 150.0,
        "inv": def_inv(), "eq": {"CPU": "c0", "GPU": "g0", "COOLER": "o0", "PSU": "p0"},
        "slot": "GPU", "temp": 34.0, "psu": 0.35, "oc": 1.0,
        "boom": False, "hash": 0.0, "lots": [], "top": [],
        "frame": 0, "drag_acc": 0.0,
    }

    def eq_item(slot):
        uid = state["eq"].get(slot)
        for it in state["inv"]:
            if it["uid"] == uid:
                return it
        return state["inv"][0]

    def save_cloud():
        if not state["user"]:
            return None
        return sb_req("leaders", "POST", {
            "name": state["user"], "password": state["pwd"],
            "money": int(state["money"]), "hash": int(state["hash"]),
            "save_data": {"inv": state["inv"], "eq": state["eq"]},
        }, {"Prefer": "resolution=merge-duplicates,return=representation"})

    # --- АВТОРИЗАЦИЯ ---
    in_nick = ft.TextField(label="Никнейм", bgcolor="#1A202C", border_color="#38BDF8", border_radius=12)
    in_pass = ft.TextField(label="Пароль", password=True, can_reveal_password=True, bgcolor="#1A202C", border_color="#38BDF8", border_radius=12)
    lbl_auth = ft.Text("", color="#EF4444", size=12, text_align=ft.TextAlign.CENTER)

    def do_auth(is_reg: bool):
        name, pwd = in_nick.value.strip(), in_pass.value.strip()
        if len(name) < 3 or len(pwd) < 4:
            lbl_auth.color, lbl_auth.value = "#EF4444", "Ник от 3 символов, пароль от 4!"
            page.update()
            return
        lbl_auth.color, lbl_auth.value = "#38BDF8", "Подключение..."
        page.update()

        ph = hash_pass(pwd)
        res = sb_req(f"leaders?name=eq.{urllib.parse.quote(name)}&select=*")
        if isinstance(res, dict) and "_error" in res:
            lbl_auth.color, lbl_auth.value = "#EF4444", res["_error"]
            page.update()
            return

        if is_reg:
            if isinstance(res, list) and len(res) > 0:
                lbl_auth.color, lbl_auth.value = "#EF4444", "Ник занят! Нажми ВОЙТИ."
                page.update()
                return
            state["user"], state["pwd"] = name, ph
            sr = save_cloud()
            if isinstance(sr, dict) and "_error" in sr:
                state["user"] = ""
                lbl_auth.color, lbl_auth.value = "#EF4444", sr["_error"]
                page.update()
                return
        else:
            if not isinstance(res, list) or len(res) == 0:
                lbl_auth.color, lbl_auth.value = "#EF4444", "Аккаунт не найден! Нажми РЕГИСТРАЦИЯ."
                page.update()
                return
            row = res[0]
            if row.get("password") != ph:
                lbl_auth.color, lbl_auth.value = "#EF4444", "Неверный пароль!"
                page.update()
                return
            state["user"], state["pwd"] = name, ph
            state["money"] = float(row.get("money", 150.0))
            sd = row.get("save_data")
            if isinstance(sd, dict):
                if sd.get("inv"):
                    state["inv"] = sd["inv"]
                if sd.get("eq"):
                    state["eq"] = sd["eq"]

        lbl_badge.value = f"👤 {name}"
        page.controls.clear()
        page.add(app_view)
        draw_inv_shop()
        check_payouts()
        load_market()
        load_top()
        page.update()
    auth_view = ft.Container(
        content=ft.Column([
            ft.Text("⚡ PC-Simulator", size=24, weight=ft.FontWeight.BOLD, color="#38BDF8"),
            ft.Text("Единый аккаунт для ПК и телефона + живой рынок игроков", size=12, color="#94A3B8", text_align=ft.TextAlign.CENTER),
            in_nick, in_pass, lbl_auth,
            ft.Row([
                ft.Button(content=ft.Text("ВОЙТИ", weight=ft.FontWeight.BOLD), height=46, expand=True,
                          style=ft.ButtonStyle(bgcolor="#10B981", color="#FFF", shape=ft.RoundedRectangleBorder(radius=12)),
                          on_click=lambda e: do_auth(False)),
                ft.Button(content=ft.Text("РЕГИСТРАЦИЯ", weight=ft.FontWeight.BOLD), height=46, expand=True,
                          style=ft.ButtonStyle(bgcolor="#0284C7", color="#FFF", shape=ft.RoundedRectangleBorder(radius=12)),
                          on_click=lambda e: do_auth(True)),
            ], spacing=8),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=12),
        expand=True, padding=20,
    )

    # --- 3D-ПК С ВРАЩЕНИЕМ ПАЛЬЦЕМ (23 КАДРА ИЗ BLENDER) ---
    # --- 3D-ПК С ВРАЩЕНИЕМ ПАЛЬЦЕМ (23 КАДРА ИЗ BLENDER) ---
    # --- 3D-ПК С ПЛАВНЫМ ВРАЩЕНИЕМ И ИНЕРЦИЕЙ (50 КАДРОВ WEBP) ---
    # --- 3D-ПК С ПЛАВНЫМ ВРАЩЕНИЕМ И ИНЕРЦИЕЙ (50 КАДРОВ WEBP) ---
    # --- 3D-ПК С ПЛАВНЫМ ВРАЩЕНИЕМ И ИНЕРЦИЕЙ (100 КАДРОВ WEBP) ---
    # --- 3D-ПК С АВТО-СМЕНОЙ КОРПУСА ПРИ УСТАНОВКЕ RTX 5090 ---
    TOTAL_FRAMES = 100
    PRO_FRAMES = 100
    IDX_5090 = len(PARTS["GPU"]) - 1  # Последняя видеокарта в списке (RTX 5090 32GB)

    state["vel"] = 0.0
    state["frame_f"] = 0.0
    state["target_f"] = 0.0
    state["is_pro"] = False

    def make_frames(prefix: str, count: int):
        return [
            ft.Image(
                src=f"{prefix}_{i}.webp",
                width=260,
                height=195,
                fit=ft.BoxFit.CONTAIN,
                opacity=1.0 if i == 0 else 0.0,
                gapless_playback=True,
            )
            for i in range(count)
        ]

    base_frames = make_frames("pc", TOTAL_FRAMES)
    pro_frames = None  # Загрузим при установке RTX 5090, чтобы не грузить память заранее

    pc_stack = ft.Stack(base_frames, width=260, height=195)

    def active_frames():
        return pro_frames if (state["is_pro"] and pro_frames) else base_frames

    def set_frame(idx: int):
        frames = active_frames()
        cnt = len(frames)
        new_f = idx % cnt
        old_f = state["frame"] % cnt
        if new_f != old_f:
            frames[new_f].opacity = 1.0
            frames[old_f].opacity = 0.0
        state["frame"] = new_f

    def sync_case_model():
        nonlocal pro_frames
        has_5090 = eq_item("GPU")["idx"] == IDX_5090
        if has_5090 != state["is_pro"]:
            state["is_pro"] = has_5090
            if has_5090 and pro_frames is None:
                pro_frames = make_frames("pc_pro", PRO_FRAMES)
            frames = active_frames()
            cur = state["frame"] % len(frames)
            for i, img in enumerate(frames):
                img.opacity = 1.0 if i == cur else 0.0
            pc_stack.controls = frames

    def rotate_step(step: int):
        state["target_f"] += step * 2.5

    def on_pc_drag(e: ft.DragUpdateEvent):
        dx = 0.0
        if getattr(e, "local_delta", None) is not None:
            dx = e.local_delta.x
        elif getattr(e, "primary_delta", None) is not None:
            dx = e.primary_delta
        dx = max(-25.0, min(25.0, dx))
        state["target_f"] += dx / 5.0

    pc_box = ft.Column(
        [
            ft.GestureDetector(
                drag_interval=16,
                on_horizontal_drag_update=on_pc_drag,
                content=ft.Container(
                    content=pc_stack,
                    width=265,
                    height=180,
                    alignment=ft.Alignment.CENTER,
                    border_radius=14,
                    gradient=ft.LinearGradient(
                        begin=ft.Alignment.TOP_CENTER,
                        end=ft.Alignment.BOTTOM_CENTER,
                        colors=["#263147", "#141923"],
                    ),
                    border=ft.Border.all(1.5, "#38BDF8"),
                ),
            ),
            ft.Row(
                [
                    ft.IconButton(ft.Icons.ROTATE_LEFT, icon_size=22, on_click=lambda e: rotate_step(-2)),
                    ft.Text("360°", size=12, color="#94A3B8"),
                    ft.IconButton(ft.Icons.ROTATE_RIGHT, icon_size=22, on_click=lambda e: rotate_step(2)),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=16,
            ),
        ],
        spacing=2,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    def render_pc():
        sync_case_model()
        t = state["temp"]
        pc_stack.opacity = 0.35 if state["boom"] else 1.0
        if state["boom"]:
            col = "#475569"
        elif state["is_pro"]:
            col = "#A855F7" if t < 85 else "#EF4444"  # Неоновая рамка для кастомной сборки с 5090
        else:
            col = "#38BDF8" if t < 75 else ("#F59E0B" if t < 92 else "#EF4444")
        pc_box.controls[0].content.border = ft.Border.all(2 if (t >= 92 or state["is_pro"]) else 1.5, col)


    def explode(reason):
        state["boom"] = True
        for s in ("CPU", "GPU", "PSU"):
            it = eq_item(s)
            it["wear"] = max(0.0, it["wear"] - random.uniform(35, 65))
        save_cloud()

    # --- ШКАЛЫ И СТАТИСТИКА ---
    t_fill = ft.Container(width=12, height=30, bgcolor="#10B981", border_radius=6)
    lbl_t = ft.Text("34 °C", size=11, weight=ft.FontWeight.BOLD)
    p_fill = ft.Container(width=12, height=45, bgcolor="#3B82F6", border_radius=6)
    lbl_p = ft.Text("35 %", size=11, weight=ft.FontWeight.BOLD)

    def gauge(title, fill, txt):
        return ft.Column([
            ft.Text(title, size=11, color="#94A3B8"),
            ft.Container(content=fill, width=12, height=135, bgcolor="#1E293B", border_radius=6, alignment=ft.Alignment.BOTTOM_CENTER),
            txt,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)

    lbl_badge = ft.Text("👤 Игрок", size=12, color="#38BDF8", weight=ft.FontWeight.BOLD)
    lbl_money = ft.Text("$150", size=16, weight=ft.FontWeight.BOLD)
    lbl_hash = ft.Text("26 MH/s", size=16, weight=ft.FontWeight.BOLD)
    lbl_inc = ft.Text("+$0.4", size=16, weight=ft.FontWeight.BOLD, color="#10B981")

    def do_logout(e):
        save_cloud()
        state["user"], state["money"] = "", 150.0
        state["inv"], state["eq"] = def_inv(), {"CPU": "c0", "GPU": "g0", "COOLER": "o0", "PSU": "p0"}
        page.controls.clear()
        page.add(ft.SafeArea(content=auth_view, expand=True))
        page.update()

    stats_bar = ft.Container(
        content=ft.Column([
            ft.Row([lbl_badge, ft.TextButton("Выйти", on_click=do_logout, style=ft.ButtonStyle(padding=0))], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([
                ft.Column([ft.Text("Баланс", size=10, color="#94A3B8"), lbl_money], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
                ft.Column([ft.Text("Хешрейт", size=10, color="#94A3B8"), lbl_hash], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
                ft.Column([ft.Text("Доход/с", size=10, color="#94A3B8"), lbl_inc], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=1),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
        ], spacing=2),
        padding=8, bgcolor="#181C28", border_radius=12, border=ft.Border.all(1, "#252B3B"),
    )

    # --- СБОРКА ---
    lbl_oc = ft.Text("100 %", size=13, weight=ft.FontWeight.BOLD)

    def on_oc(e):
        state["oc"] = round(e.control.value, 2)
        lbl_oc.value = f"{int(state['oc'] * 100)} %"
        page.update()

    sl_oc = ft.Slider(min=1.0, max=2.5, divisions=30, value=1.0, on_change=on_oc, expand=True)
    dd_slot = ft.Dropdown(
        value="GPU", bgcolor="#1E2433", border_color="#2E3648", border_radius=10, text_size=12,
        options=[ft.dropdown.Option(key=k, text=v) for k, v in SLOT_LABELS.items()],
    )
    inv_col = ft.Column(spacing=6)
    shop_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)

    def repair_it(uid):
        for it in state["inv"]:
            if it["uid"] == uid:
                cost = max(25, int(PARTS[it["slot"]][it["idx"]][1] * 0.35))
                if state["money"] >= cost:
                    state["money"] -= cost
                    it["wear"] = 100.0
                    save_cloud()
                    draw_inv_shop()
                break

    def equip_it(uid):
        for it in state["inv"]:
            if it["uid"] == uid:
                state["eq"][it["slot"]] = uid
                save_cloud()
                draw_inv_shop()
                break

    def sell_it(uid):
        s = state["slot"]
        if state["eq"][s] == uid:
            return
        target = next((it for it in state["inv"] if it["uid"] == uid), None)
        if not target:
            return

        bp = max(50, PARTS[s][target["idx"]][1])
        rec_price = max(10, int(bp * (0.35 + 0.5 * (target["wear"] / 100.0))))
        price_in = ft.TextField(
            label="Цена продажи ($)",
            value=str(rec_price),
            keyboard_type=ft.KeyboardType.NUMBER,
            bgcolor="#1A202C",
            border_color="#38BDF8",
        )

        def confirm_sell(e):
            raw = "".join(ch for ch in (price_in.value or "") if ch.isdigit())
            price = max(1, min(10_000_000, int(raw))) if raw else rec_price
            page.pop_dialog()
            for i, it in enumerate(state["inv"]):
                if it["uid"] == uid:
                    lot = {
                        "id": f"l_{int(time.time())}_{random.randint(100, 999)}",
                        "seller": state["user"],
                        "slot": s,
                        "idx": it["idx"],
                        "wear": round(it["wear"], 1),
                        "price": price,
                    }
                    state["inv"].pop(i)
                    sb_req("market", "POST", lot)
                    save_cloud()
                    draw_inv_shop()
                    load_market()
                    break

        dlg = ft.AlertDialog(
            title=ft.Text(f"Продать {PARTS[s][target['idx']][0]}", size=15),
            content=price_in,
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: page.pop_dialog()),
                ft.Button(
                    content=ft.Text("Выставить"),
                    style=ft.ButtonStyle(bgcolor="#10B981", color="#FFF"),
                    on_click=confirm_sell,
                ),
            ],
        )
        page.show_dialog(dlg)
    def buy_new(s, idx):
        price = PARTS[s][idx][1]
        if state["money"] >= price:
            state["money"] -= price
            uid = f"i_{int(time.time() * 1000)}_{random.randint(10, 99)}"
            wear = 100.0 if random.random() > 0.12 else random.uniform(65.0, 82.0)
            state["inv"].append({"uid": uid, "slot": s, "idx": idx, "wear": wear})
            state["eq"][s] = uid
            save_cloud()
            draw_inv_shop()

    def draw_inv_shop():
        s = state["slot"]
        eq_u = state["eq"][s]
        cards = []
        for it in state["inv"]:
            if it["slot"] != s:
                continue
            name = PARTS[s][it["idx"]][0]
            ct, cc = get_cond(it["wear"])
            is_e = it["uid"] == eq_u
            acts = []
            if not is_e:
                acts.append(ft.TextButton("Надеть", on_click=lambda e, u=it["uid"]: equip_it(u)))
                acts.append(ft.TextButton("На рынок", on_click=lambda e, u=it["uid"]: sell_it(u)))
            if it["wear"] < 95:
                rc = max(25, int(PARTS[s][it["idx"]][1] * 0.35))
                acts.append(ft.TextButton(f"Чинить (${rc})", on_click=lambda e, u=it["uid"]: repair_it(u)))
            cards.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(f"{'✅ ' if is_e else ''}{name}", size=12, weight=ft.FontWeight.BOLD),
                        ft.Text(f"{ct} ({int(it['wear'])}%)", size=11, color=cc),
                    ], spacing=1, expand=True),
                    ft.Row(acts, spacing=0),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=8, bgcolor="#1E2433" if is_e else "#161B26", border_radius=8,
                border=ft.Border.all(1, "#38BDF8" if is_e else "#252B3B"),
            ))
        inv_col.controls = cards
        shop_row.controls = [
            ft.Container(
                content=ft.Text(f"{it[0]} (${it[1]})", size=11, color="#E2E8F0"),
                bgcolor="#1A1F2C", padding=ft.Padding.symmetric(vertical=8, horizontal=12),
                border_radius=16, border=ft.Border.all(1, "#2E3648"),
                on_click=lambda e, sl=s, ix=i: buy_new(sl, ix),
            ) for i, it in enumerate(PARTS[s]) if it[1] > 0
        ]

    def on_slot(e):
        state["slot"] = dd_slot.value
        draw_inv_shop()
        page.update()

    dd_slot.on_select = on_slot

    btn_act = ft.Button(
        content=ft.Text("⚡ СТРЕСС-ТЕСТ (+$ Бонус / Износ)", weight=ft.FontWeight.BOLD, size=12),
        height=42, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10), bgcolor="#EA580C", color="#FFF"),
    )

    def on_act(e):
        if state["boom"]:
            state["money"] = state["money"] - 150 if state["money"] >= 150 else 80.0
            for s in ("CPU", "GPU", "PSU"):
                it = eq_item(s)
                it["wear"] = max(40.0, it["wear"])
            state["boom"], state["temp"], state["oc"], sl_oc.value = False, 34.0, 1.0, 1.0
            lbl_oc.value = "100 %"
            btn_act.content.value = "⚡ СТРЕСС-ТЕСТ (+$ Бонус / Износ)"
            btn_act.style.bgcolor = "#EA580C"
            save_cloud()
            draw_inv_shop()
        else:
            state["temp"] += 15.0
            state["money"] += max(2.0, state["hash"] * 0.08)

    btn_act.on_click = on_act

    tab_build = ft.Column([
        ft.Row([pc_box, gauge("Темп.", t_fill, lbl_t), gauge("БП", p_fill, lbl_p)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Row([ft.Text("Разгон:", size=12, color="#94A3B8"), sl_oc, lbl_oc]),
        dd_slot,
        ft.Text("Твой инвентарь (сними деталь, чтобы продать):", size=11, color="#94A3B8"), inv_col,
        ft.Text("Магазин новых деталей:", size=11, color="#94A3B8"), shop_row,
        ft.Row([ft.Container(content=btn_act, expand=True)]),
    ], scroll=ft.ScrollMode.AUTO, spacing=6, expand=True)

    # --- РЫНОК И ВЫПЛАТЫ ---
    mkt_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    def check_payouts():
        if not state["user"]:
            return
        q_user = urllib.parse.quote(state["user"])
        res = sb_req(f"payouts?seller=eq.{q_user}&select=*")
        if not isinstance(res, list) or len(res) == 0:
            return
        total = 0
        for p in res:
            del_r = sb_req(
                f"payouts?id=eq.{urllib.parse.quote(str(p['id']))}",
                "DELETE",
                headers={"Prefer": "return=representation"},
            )
            if isinstance(del_r, list) and len(del_r) > 0:
                total += int(p.get("amount", 0))
        if total > 0:
            state["money"] += total
            save_cloud()
            page.show_dialog(ft.SnackBar(content=ft.Text(f"💰 Продано на рынке! Получено +${total}"), bgcolor="#10B981"))

    def buy_lot(lot):
        mine = lot["seller"] == state["user"]
        if not mine and state["money"] < lot["price"]:
            return
        res = sb_req(
            f"market?id=eq.{urllib.parse.quote(str(lot['id']))}",
            "DELETE",
            headers={"Prefer": "return=representation"},
        )
        if not isinstance(res, list) or len(res) == 0:
            load_market()
            return
        if not mine:
            state["money"] -= lot["price"]
            sb_req("payouts", "POST", {
                "id": f"p_{int(time.time() * 1000)}_{random.randint(100, 999)}",
                "seller": lot["seller"],
                "amount": int(lot["price"]),
                "item_info": PARTS[lot["slot"]][lot["idx"]][0],
            })
        state["inv"].append({
            "uid": f"m_{int(time.time() * 1000)}_{random.randint(10, 99)}",
            "slot": lot["slot"],
            "idx": lot["idx"],
            "wear": lot["wear"],
        })
        save_cloud()
        load_market()
        draw_inv_shop()
        page.update()

    def load_market(e=None):
        check_payouts()
        rem = sb_req("market?select=*&order=created_at.desc")
        state["lots"] = rem if isinstance(rem, list) else []
        cards = []
        if not state["lots"]:
            cards.append(ft.Container(content=ft.Text("На рынке пока пусто.", size=12, color="#94A3B8"), padding=20, alignment=ft.Alignment.CENTER))
        for lot in state["lots"]:
            nm = PARTS[lot["slot"]][lot["idx"]][0]
            ct, cc = get_cond(lot["wear"])
            mine = lot["seller"] == state["user"]
            cards.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(f"[{SLOT_LABELS[lot['slot']]}] {nm}", size=13, weight=ft.FontWeight.BOLD),
                        ft.Text(f"Продавец: {lot['seller']}", size=11, color="#94A3B8"),
                        ft.Text(f"{ct} ({int(lot['wear'])}%)", size=11, color=cc),
                    ], spacing=2, expand=True),
                    ft.Button(
                        content=ft.Text("Снять" if mine else f"Купить ${lot['price']}", size=12),
                        style=ft.ButtonStyle(bgcolor="#334155" if mine else "#10B981", color="#FFF"),
                        on_click=lambda e, l=lot: buy_lot(l),
                    ),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=10, bgcolor="#181C28", border_radius=10, border=ft.Border.all(1, "#2E3648"),
            ))
        mkt_col.controls = cards
        page.update()

    tab_mkt = ft.Column([
        ft.Row([ft.Text("🛒 Барахолка игроков", size=14, weight=ft.FontWeight.BOLD), ft.IconButton(ft.Icons.REFRESH, on_click=load_market)],
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        mkt_col,
    ], expand=True)

    # --- ТОП ИГРОКОВ ---
    top_col = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO, expand=True)

    def load_top(e=None):
        if state["user"]:
            save_cloud()
            rem = sb_req("leaders?select=name,money,hash&order=money.desc&limit=50")
            if isinstance(rem, list):
                state["top"] = rem
        rows = []
        for i, pl in enumerate(state["top"], 1):
            med = "🥇" if i == 1 else ("🥈" if i == 2 else ("🥉" if i == 3 else f"#{i}"))
            me = pl["name"] == state["user"]
            rows.append(ft.Container(
                content=ft.Row([
                    ft.Text(f"{med} {pl['name']}", size=13, weight=ft.FontWeight.BOLD, color="#38BDF8" if me else "#F8FAFC"),
                    ft.Text(f"${pl['money']} ({pl['hash']} MH/s)", size=12, color="#10B981"),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=10, bgcolor="#1E293B" if me else "#181C28", border_radius=8,
            ))
        top_col.controls = rows
        page.update()

    tab_top = ft.Column([
        ft.Row([ft.Text("🏆 Топ игроков", size=14, weight=ft.FontWeight.BOLD), ft.IconButton(ft.Icons.SYNC, on_click=load_top)],
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        top_col,
    ], expand=True)

    # --- НАВИГАЦИЯ СВЕРХУ ---
    body = ft.Container(content=tab_build, expand=True)

    def go_tab(idx):
        if idx == 0:
            draw_inv_shop()
            body.content = tab_build
        elif idx == 1:
            load_market()
            body.content = tab_mkt
        else:
            load_top()
            body.content = tab_top
        page.update()

    nav_row = ft.Row([
        ft.Button(content=ft.Text("🖥 Сборка", size=12), expand=True, on_click=lambda e: go_tab(0)),
        ft.Button(content=ft.Text("🛒 Рынок", size=12), expand=True, on_click=lambda e: go_tab(1)),
        ft.Button(content=ft.Text("🏆 Топ", size=12), expand=True, on_click=lambda e: go_tab(2)),
    ], spacing=6)

    app_view = ft.SafeArea(
        content=ft.Column([
            stats_bar,
            nav_row,
            body,
        ], expand=True, spacing=6),
        expand=True,
    )

    page.add(ft.SafeArea(content=auth_view, expand=True))

    # --- ИГРОВОЙ ЦИКЛ ---
    # --- ИГРОВОЙ ЦИКЛ ---
    dt = 0.05
    sync_t = 0.0
    while True:
        if state["user"]:
            ci, gi, oi, pi = eq_item("CPU"), eq_item("GPU"), eq_item("COOLER"), eq_item("PSU")
            cpu, gpu, cool, psu = PARTS["CPU"][ci["idx"]], PARTS["GPU"][gi["idx"]], PARTS["COOLER"][oi["idx"]], PARTS["PSU"][pi["idx"]]

            if not state["boom"]:
                ce = 0.0 if ci["wear"] <= 10 else (0.85 if ci["wear"] < 50 else 1.0)
                ge = 0.0 if gi["wear"] <= 10 else (0.85 if gi["wear"] < 50 else 1.0)
                th = (cpu[2] * ce + gpu[2] * ge) * (state["oc"] ** 1.45)
                state["hash"] = th
                inc = th * 0.015
                state["money"] += inc * dt

                watts = (cpu[4] + gpu[4]) * (state["oc"] ** 1.8) + cool[3] + 45
                cap = psu[2] * (0.75 if pi["wear"] < 50 else 1.0)
                state["psu"] = watts / max(100, cap)

                hm = 1.25 if (ci["wear"] < 50 or gi["wear"] < 50) else 1.0
                hg = (cpu[3] + gpu[3]) * (state["oc"] ** 2.1) * 8.2 * hm
                hd = (state["temp"] - 28.0) * cool[2] * 0.45
                state["temp"] = max(28.0, state["temp"] + (hg - hd) * dt)

                wr = 0.015 * (state["oc"] ** 2.5) * dt
                ci["wear"] = max(0.0, ci["wear"] - wr)
                gi["wear"] = max(0.0, gi["wear"] - wr * 1.2)

                if state["temp"] >= 105.0 or state["psu"] >= 1.15:
                    rsn = "ПЕРЕГРЕВ" if state["temp"] >= 105.0 else "СГОРЕЛ БП"
                    explode(rsn)
                    btn_act.content.value = f"💥 {rsn}! Восстановить ($150)"
                    btn_act.style.bgcolor = "#DC2626"
            else:
                state["temp"] = max(28.0, state["temp"] - 12 * dt)
                state["psu"], th, inc = 0.0, 0.0, 0.0

            lbl_money.value = f"${int(state['money'])}"
            lbl_hash.value = f"{int(th)} MH/s"
            lbl_inc.value = f"+${inc:.2f}"

            tr = min(1.0, max(0.05, (state["temp"] - 25) / 80.0))
            t_fill.height = int(135 * tr)
            t_fill.bgcolor = "#10B981" if state["temp"] < 75 else ("#F59E0B" if state["temp"] < 92 else "#EF4444")
            lbl_t.value = f"{int(state['temp'])} °C"

            pr = min(1.0, max(0.05, state["psu"]))
            p_fill.height = int(135 * pr)
            p_fill.bgcolor = "#3B82F6" if state["psu"] < 0.85 else ("#F59E0B" if state["psu"] <= 1.0 else "#EF4444")
            lbl_p.value = f"{int(state['psu'] * 100)} %"

            diff = state["target_f"] - state["frame_f"]
            if abs(diff) > 0.05:
                state["frame_f"] += diff * 0.25
                set_frame(int(round(state["frame_f"])))

            render_pc()
            page.update()

            sync_t += dt
            if sync_t >= 15.0:
                sync_t = 0.0
                check_payouts()
                save_cloud()

        await asyncio.sleep(dt)

ft.run(main, assets_dir="assets")
