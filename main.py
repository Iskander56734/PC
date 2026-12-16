import asyncio
import math
import random
import flet as ft
import flet.canvas as cv

# База реальных комплектующих:
# CPU / GPU: (Название, Цена, Хешрейт MH/s, Тепловыделение, Потребление Вт)
# COOLER: (Название, Цена, Охлаждение, Потребление Вт)
# PSU: (Название, Цена, Мощность Вт)
# База популярных, легендарных и новейших комплектующих:
# CPU / GPU: (Название, Цена, Хешрейт MH/s, Тепловыделение, Потребление Вт)
# COOLER: (Название, Цена, Охлаждение, Потребление Вт)
# PSU: (Название, Цена, Мощность Вт)
PARTS = {
    "CPU": [
        # Бюджет и легенды прошлого
        ("Intel Core i3-12100F", 0, 12, 1.0, 65),
        ("Intel Xeon E5-2670 v3", 90, 18, 1.4, 120),
        ("Intel Core i7-4790K (Легенда)", 140, 22, 1.5, 95),
        ("AMD Ryzen 5 3600", 190, 26, 1.2, 65),
        ("Intel Core i5-12400F", 240, 32, 1.2, 75),
        # Народные хиты
        ("AMD Ryzen 5 5600X", 300, 38, 1.3, 85),
        ("Intel Core i5-13600K", 420, 52, 1.9, 180),
        ("AMD Ryzen 5 7500F", 480, 58, 1.3, 80),
        ("Intel Core i5-14600K", 560, 68, 2.0, 185),
        # Игровые короли и предтопы
        ("AMD Ryzen 7 5800X3D", 680, 82, 1.6, 105),
        ("Intel Core i7-14700K", 850, 105, 2.5, 250),
        ("AMD Ryzen 7 7800X3D", 980, 118, 1.5, 110),
        ("AMD Ryzen 7 9800X3D", 1250, 148, 1.7, 125),
        # Флагманы и монстры разгона
        ("Intel Core i9-13900KS", 1450, 170, 3.1, 300),
        ("Intel Core i9-14900K", 1650, 195, 3.2, 310),
        ("Intel Core Ultra 9 285K", 1900, 220, 2.4, 240),
        ("AMD Ryzen 9 7950X", 2150, 250, 2.6, 230),
        ("AMD Ryzen 9 9950X3D", 2600, 310, 2.5, 220),
        ("AMD Threadripper 7980X", 4500, 520, 3.8, 350),
    ],
    "GPU": [
        # Бюджет и легенды майнинга/гейминга
        ("GTX 1050 Ti 4GB", 0, 14, 0.9, 75),
        ("RX 580 8GB (Легенда)", 110, 28, 1.4, 185),
        ("GTX 1660 Super", 180, 34, 1.2, 125),
        ("GTX 1080 Ti 11GB (Король)", 280, 48, 1.8, 250),
        ("RTX 2060 Super 8GB", 350, 54, 1.4, 175),
        # Народные видеокарты
        ("RTX 3060 12GB", 430, 64, 1.5, 170),
        ("RX 6700 XT 12GB", 520, 76, 1.6, 230),
        ("RTX 4060 Ti 16GB", 620, 88, 1.3, 165),
        ("RTX 3080 10GB", 750, 112, 2.2, 320),
        # Предтопы и новинки
        ("RX 7800 XT 16GB", 890, 130, 1.8, 260),
        ("RTX 4070 Ti Super", 1100, 160, 2.0, 285),
        ("RX 7900 XTX 24GB", 1350, 195, 2.4, 355),
        ("RX 9070 XT 16GB", 1550, 220, 2.1, 300),
        ("RTX 4080 Super", 1800, 255, 2.2, 320),
        ("RTX 5070 Ti 16GB", 2100, 290, 2.1, 300),
        # Абсолютные флагманы
        ("RTX 3090 Ti 24GB", 2400, 330, 3.0, 450),
        ("RTX 5080 16GB", 2800, 385, 2.5, 360),
        ("RTX 4090 24GB", 3400, 460, 2.9, 450),
        ("RTX 5090 32GB", 4800, 650, 3.6, 575),
    ],
    "COOLER": [
        ("Боксовый кулер Intel/AMD", 0, 1.0, 5),
        ("ID-Cooling SE-224-XTS", 80, 1.4, 8),
        ("DeepCool AK620", 180, 1.9, 12),
        ("Noctua NH-D15 G2", 320, 2.5, 15),
        ("СЖО Arctic Liquid Freezer III 360", 520, 3.3, 25),
        ("СЖО NZXT Kraken Elite 360", 850, 4.1, 30),
        ("Кастомная водянка (2 радиатора)", 1400, 5.4, 45),
        ("Чиллер (Фреонка)", 2400, 7.5, 120),
        ("Стакан с жидким азотом (LN2)", 4200, 12.0, 10),
    ],
    "PSU": [
        ("Aerocool VX Plus 450W", 0, 450),
        ("DeepCool PK650D 650W", 160, 650),
        ("be quiet! Pure Power 12 M 850W", 320, 850),
        ("MSI MPG A1000G PCIE5 1000W", 520, 1000),
        ("ASUS ROG Thor 1200W Platinum II", 850, 1200),
        ("Corsair AX1600i 1600W Titanium", 1400, 1600),
    ],
}

SLOT_LABELS = {
    "GPU": "Видеокарта",
    "CPU": "Процессор",
    "COOLER": "Охлаждение",
    "PSU": "Блок питания",
}


async def main(page: ft.Page):
    page.adaptive = True
    page.title = "PC Overclock & Mining Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12151E"
    page.padding = 12
    page.window.width = 430
    page.window.height = 820

    state = {
        "money": 250.0,
        "equipped": {"CPU": 0, "GPU": 0, "COOLER": 0, "PSU": 0},
        "owned": {"CPU": {0}, "GPU": {0}, "COOLER": {0}, "PSU": {0}},
        "selected_slot": "GPU",
        "temp": 34.0,
        "psu_load": 0.35,
        "oc": 1.0,
        "exploded": False,
        "explode_reason": "",
        "fan_angle": 0.0,
        "particles": [],
    }

    # --- ВЕКТОРНЫЙ ХОЛСТ КОРПУСА ПК ---
    pc_canvas = cv.Canvas(width=285, height=230)

    def draw_fan(shapes, cx, cy, r, angle, color, blades=3, fill_center=False):
        shapes.append(
            cv.Circle(cx, cy, r, paint=ft.Paint(color=color, style=ft.PaintingStyle.STROKE, stroke_width=1.6))
        )
        if fill_center:
            shapes.append(
                cv.Circle(cx, cy, r * 0.32, paint=ft.Paint(color="#F59E0B", style=ft.PaintingStyle.FILL))
            )
        for i in range(blades):
            rad = math.radians(angle + i * (360 / blades))
            x1 = cx + math.cos(rad) * (r * 0.32 if fill_center else 0)
            y1 = cy + math.sin(rad) * (r * 0.32 if fill_center else 0)
            x2 = cx + math.cos(rad) * (r - 2)
            y2 = cy + math.sin(rad) * (r - 2)
            shapes.append(cv.Line(x1, y1, x2, y2, paint=ft.Paint(color=color, stroke_width=1.8)))

    def render_pc():
        temp = state["temp"]
        exploded = state["exploded"]

        c_case = "#334155" if not exploded else "#1E293B"
        c_cpu = "#A855F7" if not exploded else "#475569"
        c_ram = "#38BDF8" if not exploded else "#475569"
        c_gpu = "#10B981" if temp < 85 else ("#F59E0B" if not exploded else "#475569")
        c_front = "#8B5CF6" if not exploded else "#475569"
        c_psu = "#F59E0B" if state["psu_load"] <= 1.0 else "#EF4444"
        if exploded:
            c_psu = "#475569"

        shapes = [
            # Ножки корпуса
            cv.Rect(34, 212, 26, 6, border_radius=2, paint=ft.Paint(color="#1E293B", style=ft.PaintingStyle.FILL)),
            cv.Rect(218, 212, 26, 6, border_radius=2, paint=ft.Paint(color="#1E293B", style=ft.PaintingStyle.FILL)),
            # Основной корпус
            cv.Rect(18, 12, 245, 200, border_radius=12, paint=ft.Paint(color="#1A202C", style=ft.PaintingStyle.FILL)),
            cv.Rect(
                18, 12, 245, 200, border_radius=12,
                paint=ft.Paint(color=c_case, style=ft.PaintingStyle.STROKE, stroke_width=2),
            ),
            # Внутренний отсек материнской платы
            cv.Rect(
                28, 22, 178, 134, border_radius=6,
                paint=ft.Paint(color="#283142", style=ft.PaintingStyle.STROKE, stroke_width=1.5),
            ),
            # Кожух БП снизу
            cv.Rect(28, 162, 178, 40, border_radius=4, paint=ft.Paint(color="#161B26", style=ft.PaintingStyle.FILL)),
            # Блок питания (оранжевый акцент)
            cv.Rect(36, 170, 32, 24, border_radius=3, paint=ft.Paint(color=c_psu, style=ft.PaintingStyle.FILL)),
            # Вентиляционные прорези кожуха БП
            cv.Line(82, 172, 82, 192, paint=ft.Paint(color="#334155", stroke_width=2)),
            cv.Line(92, 172, 92, 192, paint=ft.Paint(color="#334155", stroke_width=2)),
            cv.Line(102, 172, 102, 192, paint=ft.Paint(color="#334155", stroke_width=2)),
            # Кулер CPU (квадратный кожух)
            cv.Rect(
                86, 40, 42, 42, border_radius=4,
                paint=ft.Paint(color="#475569", style=ft.PaintingStyle.STROKE, stroke_width=1.5),
            ),
            # 2 плашки оперативной памяти (RAM)
            cv.Rect(136, 40, 4, 42, border_radius=1, paint=ft.Paint(color=c_ram, style=ft.PaintingStyle.FILL)),
            cv.Rect(144, 40, 4, 42, border_radius=1, paint=ft.Paint(color=c_ram, style=ft.PaintingStyle.FILL)),
            # Видеокарта (GPU)
            cv.Rect(
                42, 108, 152, 32, border_radius=5,
                paint=ft.Paint(color=c_gpu, style=ft.PaintingStyle.STROKE, stroke_width=1.8),
            ),
            # Линия питания GPU (пунктир/дуга к кожуху БП)
            cv.Line(145, 140, 128, 162, paint=ft.Paint(color="#64748B", stroke_width=1.5)),
        ]

        # Вентилятор CPU (6 лопастей с оранжевым центром)
        draw_fan(shapes, 107, 61, 16, state["fan_angle"], c_cpu, blades=6, fill_center=True)

        # 2 вентилятора GPU
        draw_fan(shapes, 82, 124, 11, -state["fan_angle"] * 1.3, c_gpu, blades=3)
        draw_fan(shapes, 154, 124, 11, -state["fan_angle"] * 1.3, c_gpu, blades=3)

        # 3 фронтальных корпусных вентилятора справа

        # 3 фронтальных корпусных вентилятора справа
        for fy in (54, 112, 170):
            draw_fan(shapes, 234, fy, 22, state["fan_angle"] * 0.8, c_front, blades=3)

        # Искры / взрыв
        for p in state["particles"]:
            p_color = "#EF4444" if p[4] > 0.5 else "#FACC15"
            shapes.append(
                cv.Circle(p[0], p[1], p[5], paint=ft.Paint(color=p_color, style=ft.PaintingStyle.FILL))
            )

        pc_canvas.shapes = shapes

    def trigger_explosion(reason):
        state["exploded"] = True
        state["explode_reason"] = reason
        for _ in range(55):
            state["particles"].append([
                140 + random.uniform(-40, 40),
                110 + random.uniform(-30, 30),
                random.uniform(-170, 170),
                random.uniform(-170, 170),
                random.uniform(0.6, 1.4),
                random.uniform(2, 5),
            ])

    # --- ВЕРТИКАЛЬНЫЕ ИНДИКАТОРЫ СПРАВА (ТЕМП И БП) ---
    temp_fill = ft.Container(width=12, height=30, bgcolor="#10B981", border_radius=6)
    txt_temp_val = ft.Text("34 °C", size=11, weight=ft.FontWeight.BOLD, color="#E2E8F0")

    psu_fill = ft.Container(width=12, height=45, bgcolor="#3B82F6", border_radius=6)
    txt_psu_val = ft.Text("35 %", size=11, weight=ft.FontWeight.BOLD, color="#E2E8F0")

    def make_gauge(title, fill_container, val_text):
        bar_bg = ft.Container(
            content=fill_container,
            width=12,
            height=155,
            bgcolor="#1E293B",
            border_radius=6,
            alignment=ft.Alignment.BOTTOM_CENTER,
            padding=0,
        )
        return ft.Column(
            [
                ft.Text(title, size=11, color="#94A3B8"),
                bar_bg,
                val_text,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
        )

    top_stage = ft.Row(
        [
            pc_canvas,
            make_gauge("Темп.", temp_fill, txt_temp_val),
            make_gauge("БП", psu_fill, txt_psu_val),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # --- ПАНЕЛЬ СТАТИСТИКИ (БАЛАНС / ХЕШРЕЙТ / ДОХОД) ---
    txt_money = ft.Text("$250", size=16, weight=ft.FontWeight.BOLD, color="#F8FAFC")
    txt_hash = ft.Text("38 MH/s", size=16, weight=ft.FontWeight.BOLD, color="#F8FAFC")
    txt_income = ft.Text("$7.6", size=16, weight=ft.FontWeight.BOLD, color="#10B981")

    stats_bar = ft.Container(
        content=ft.Row(
            [
                ft.Column(
                    [ft.Text("Баланс", size=11, color="#94A3B8"), txt_money],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                ),
                ft.Column(
                    [ft.Text("Хешрейт", size=11, color="#94A3B8"), txt_hash],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                ),
                ft.Column(
                    [ft.Text("Доход / сек", size=11, color="#94A3B8"), txt_income],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
        ),
        padding=ft.Padding.symmetric(vertical=10, horizontal=8),
        bgcolor="#181C28",
        border_radius=12,
        border=ft.Border.all(1, "#252B3B"),
    )

    # --- ПОЛЗУНОК РАЗГОНА ---
    txt_oc_pct = ft.Text("100 %", size=13, weight=ft.FontWeight.BOLD, color="#E2E8F0")

    def on_oc_change(e):
        state["oc"] = round(e.control.value, 2)
        txt_oc_pct.value = f"{int(state['oc'] * 100)} %"
        page.update()

    slider_oc = ft.Slider(
        min=1.0,
        max=2.5,
        divisions=30,
        value=1.0,
        active_color="#93C5FD",
        inactive_color="#2A3142",
        thumb_color="#BFDBFE",
        on_change=on_oc_change,
        expand=True,
    )

    oc_section = ft.Column(
        [
            ft.Text("Частота разгона", size=12, color="#94A3B8"),
            ft.Row([slider_oc, txt_oc_pct], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ],
        spacing=0,
    )

    # --- ВЫБОР ОТСЕКА И ДЕТАЛЕЙ ---
    parts_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)

    def select_part(slot, idx):
        if state["exploded"]:
            return
        part = PARTS[slot][idx]
        price = part[1]
        if idx in state["owned"][slot]:
            state["equipped"][slot] = idx
        elif state["money"] >= price:
            state["money"] -= price
            state["owned"][slot].add(idx)
            state["equipped"][slot] = idx
        rebuild_parts_buttons()
        update_dropdown_label()

    def rebuild_parts_buttons():
        slot = state["selected_slot"]
        items = PARTS[slot]
        eq_idx = state["equipped"][slot]
        owned_set = state["owned"][slot]

        btns = []
        for i, item in enumerate(items):
            name, price = item[0], item[1]
            is_eq = i == eq_idx
            is_owned = i in owned_set

            label = name if is_owned else f"{name} (${price})"
            bg = "#BAE6FD" if is_eq else ("#252B3B" if is_owned else "#1A1F2C")
            fg = "#0F172A" if is_eq else ("#E2E8F0" if is_owned else "#94A3B8")

            btn = ft.Container(
                content=ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=fg),
                bgcolor=bg,
                padding=ft.Padding.symmetric(vertical=10, horizontal=14),
                border_radius=20,
                border=ft.Border.all(1, "#38BDF8" if is_eq else "#2E3648"),
                on_click=lambda e, s=slot, idx=i: select_part(s, idx),
            )
            btns.append(btn)

        parts_row.controls = btns

    dd_slot = ft.Dropdown(
        value="GPU",
        options=[
            ft.dropdown.Option(key="GPU", text="Видеокарта"),
            ft.dropdown.Option(key="CPU", text="Процессор"),
            ft.dropdown.Option(key="COOLER", text="Охлаждение"),
            ft.dropdown.Option(key="PSU", text="Блок питания"),
        ],
        bgcolor="#1E2433",
        border_color="#2E3648",
        border_radius=10,
        text_size=13,
    )

    def update_dropdown_label():
        for opt in dd_slot.options:
            eq_name = PARTS[opt.key][state["equipped"][opt.key]][0]
            opt.text = f"{SLOT_LABELS[opt.key]}: {eq_name}"

    def on_slot_change(e):
        state["selected_slot"] = dd_slot.value
        rebuild_parts_buttons()
        page.update()

    dd_slot.on_select = on_slot_change

    # --- КНОПКА СТРЕСС-ТЕСТА / РЕМОНТА ---
    btn_action = ft.Button(
        content=ft.Text("⚡ СТРЕСС-ТЕСТ (+$ Бонус)", weight=ft.FontWeight.BOLD, size=13),
        height=44,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor="#EA580C",
            color="#FFFFFF",
        ),
    )

    def on_action_click(e):
        if state["exploded"]:
            repair_cost = 120 + sum(state["equipped"].values()) * 60
            if state["money"] >= repair_cost:
                state["money"] -= repair_cost
            else:
                state["equipped"] = {"CPU": 0, "GPU": 0, "COOLER": 0, "PSU": 0}
                state["money"] = 100.0
            state["exploded"] = False
            state["temp"] = 34.0
            state["oc"] = 1.0
            slider_oc.value = 1.0
            txt_oc_pct.value = "100 %"
            btn_action.content.value = "⚡ СТРЕСС-ТЕСТ (+$ Бонус)"
            btn_action.style.bgcolor = "#EA580C"
            update_dropdown_label()
            rebuild_parts_buttons()
        else:
            state["temp"] += 15.0
            cpu_h = PARTS["CPU"][state["equipped"]["CPU"]][2]
            gpu_h = PARTS["GPU"][state["equipped"]["GPU"]][2]
            state["money"] += (cpu_h + gpu_h) * state["oc"] * 0.4

    btn_action.on_click = on_action_click

    update_dropdown_label()
    rebuild_parts_buttons()

    page.add(
        top_stage,
        stats_bar,
        oc_section,
        ft.Column(
            [
                ft.Text("Отсек корпуса", size=12, color="#94A3B8"),
                dd_slot,
                ft.Text("Выбор детали", size=12, color="#94A3B8"),
                parts_row,
            ],
            spacing=6,
        ),
        ft.Row([ft.Container(content=btn_action, expand=True)]),
    )

    # --- ИГРОВОЙ ЦИКЛ ---
    dt = 0.05
    while True:
        cpu = PARTS["CPU"][state["equipped"]["CPU"]]
        gpu = PARTS["GPU"][state["equipped"]["GPU"]]
        cooler = PARTS["COOLER"][state["equipped"]["COOLER"]]
        psu = PARTS["PSU"][state["equipped"]["PSU"]]

        if not state["exploded"]:
            total_hash = (cpu[2] + gpu[2]) * (state["oc"] ** 1.55)
            income = total_hash * 0.22
            state["money"] += income * dt

            watts = (cpu[4] + gpu[4]) * (state["oc"] ** 1.8) + cooler[3] + 45
            state["psu_load"] = watts / psu[2]

            heat_gen = (cpu[3] + gpu[3]) * (state["oc"] ** 2.1) * 8.2
            heat_diss = (state["temp"] - 28.0) * cooler[2] * 0.45
            state["temp"] = max(28.0, state["temp"] + (heat_gen - heat_diss) * dt)

            state["fan_angle"] = (state["fan_angle"] + 340 * state["oc"] * dt) % 360

            if (state["temp"] > 84 or state["psu_load"] > 0.95) and random.random() < 0.4:
                state["particles"].append([
                    random.uniform(50, 210),
                    random.uniform(45, 180),
                    random.uniform(-35, 35),
                    random.uniform(-60, -20),
                    0.8,
                    random.uniform(1.5, 3.0),
                ])

            if state["temp"] >= 105.0 or state["psu_load"] >= 1.15:
                reason = "ПЕРЕГРЕВ" if state["temp"] >= 105.0 else "СГОРЕЛ БП"
                trigger_explosion(reason)
                repair_cost = 120 + sum(state["equipped"].values()) * 60
                btn_action.content.value = f"💥 {reason}! Ремонт (${repair_cost})"
                btn_action.style.bgcolor = "#DC2626"
                total_hash = 0.0
                income = 0.0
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
        txt_income.value = f"+${income:.1f}"

        temp_ratio = min(1.0, max(0.05, (state["temp"] - 25) / 80.0))
        temp_fill.height = int(155 * temp_ratio)
        temp_fill.bgcolor = "#10B981" if state["temp"] < 75 else ("#F59E0B" if state["temp"] < 92 else "#EF4444")
        txt_temp_val.value = f"{int(state['temp'])} °C"

        psu_ratio = min(1.0, max(0.05, state["psu_load"]))
        psu_fill.height = int(155 * psu_ratio)
        psu_fill.bgcolor = "#3B82F6" if state["psu_load"] < 0.85 else ("#F59E0B" if state["psu_load"] <= 1.0 else "#EF4444")
        txt_psu_val.value = f"{int(state['psu_load'] * 100)} %"

        render_pc()
        page.update()
        await asyncio.sleep(dt)


ft.run(main)
