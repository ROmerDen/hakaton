import json
import os
import random

STENA = "#"
POL = "."
IGROK = "@"
ROBOT = "M"
APTECHKA = "+"
DETAL = "*"
ZAPISKA = "?"
LUK = "v"
ORUZHIE = "W"

FAIL_SOHRANENIYA = "save_game.json"

MAX_ZDOROVIE_IGROKA = 100
LECENIE_APTECHKA = 38

URON_BEZ_ORUZHIA = 5
ORUZHIE_PO_URONU = [
    ("Разрядник", 20),
    ("Бита", 15),
    ("Труба", 10),
]


def sila_udara_po_inventaryu(inv):
    sila = URON_BEZ_ORUZHIA
    for imya_oruzhia, bonus in ORUZHIE_PO_URONU:
        if any(imya_oruzhia in predmet for predmet in inv):
            sila = max(sila, bonus)
    return sila


SLOGNOST_UR = {
    "1": ("Лёгкая", 0.75, 0.75),
    "2": ("Нормальная", 1.0, 1.0),
    "3": ("Сложная", 1.25, 1.25),
}


def primenit_slognost_k_urovnyu(uroven, kod_slognosti):
    if kod_slognosti not in SLOGNOST_UR:
        return
    _, mn_hp, mn_uron = SLOGNOST_UR[kod_slognosti]
    for v in uroven["vragi"]:
        v["hp"] = max(1, int(round(v["hp"] * mn_hp)))
        v["uron"] = max(1, int(round(v["uron"] * mn_uron)))


def vybor_slognosti():
    while True:
        print("\n--- Сложность ---")
        print("  1 — Лёгкая      (враги слабее, проще пройти)")
        print("  2 — Нормальная  (как задумано)")
        print("  3 — Сложная     (враги живучее и больнее)")
        s = input("Введи 1, 2 или 3: ").strip()
        if s in SLOGNOST_UR:
            return s
        print("Нужно ввести только 1, 2 или 3.")


def ochistka():
    os.system("cls")

def privetstvie():
    print("==========================================")
    print("       игра про 3 этажа")
    print("==========================================")
    print(" Ты техник. Нужно спуститься на три этажа вниз")
    print(" и выйти через люк внизу.")
    print("")
    print(" Люки на карте — буква v. Роботы — M.")
    print(" Плюс аптечка, вопросик записка, звёздочка деталь,")
    print(" W — можно бить. У люка всегда кто-то стоит.")
    print("==========================================\n")


KARTI_SHABLONY = [
    {
        "nazvanie": "Этаж 1",
        "opis": "Тут ещё светло. Пахнет сыростью.",
        "setka": [
            "############",
            "#..........#",
            "#.#..#..#..#",
            "#..........#",
            "#.##....##.#",
            "#..........#",
            "#.#.####.#.#",
            "#..........#",
            "#..#....#..#",
            "#...#.#....#",
            "#...###....#",
            "############",
        ],
        "start_pos": [1, 1],
        "vihod_pos": [5, 9],
        "veshi": {
            "4,3": {"tip": "detal", "imya": "Ржавая гайка"},
            "8,3": {"tip": "aptechka", "imya": "Старый бинт"},
            "5,5": {"tip": "zapiska", "imya": "Записка на столе", "text": "Тут кто-то написал: роботы глючат, лучше не ходить одному. Конец."},
            "6,7": {"tip": "oruzhie", "imya": "Труба", "uron": 10},
        },
        "vragi": [{"x": 5, "y": 8, "hp": 42, "uron": 8, "name": "Тележка-уборщик"}]
    },
    {
        "nazvanie": "Этаж 2",
        "opis": "Темнее и холоднее. Где-то стучит железо.",
        "setka": [
            "##############",
            "#............#",
            "#.##.....##..#",
            "#............#",
            "#..###.###...#",
            "#....#.#.#...#",
            "#....#.#.#...#",
            "#..#..#..#...#",
            "#..######....#",
            "#............#",
            "#............#",
            "##############",
        ],
        "start_pos": [1, 1],
        "vihod_pos": [6, 6],
        "veshi": {
            "4,3": {"tip": "aptechka", "imya": "Аптечка техпролёта"},
            "8,3": {"tip": "detal", "imya": "Провод"},
            "10,3": {"tip": "zapiska", "imya": "Бумажка с доски", "text": "Выключатель не всегда помогает. Если что — бей сильнее. Подпись неразборчива."},
            "8,9": {"tip": "oruzhie", "imya": "Бита", "uron": 15},
        },
        "vragi": [{"x": 6, "y": 5, "hp": 62, "uron": 11, "name": "Охранник"}]
    },
    {
        "nazvanie": "Этаж 3",
        "opis": "Самый низ. Шумит что-то в стене.",
        "setka": [
            "############",
            "#..........#",
            "#..##..##..#",
            "#..........#",
            "#..##.###..#",
            "#...#.#....#",
            "#...#.#....#",
            "#....#.....#",
            "#..........#",
            "#..........#",
            "#..........#",
            "############",
        ],
        "start_pos": [1, 1],
        "vihod_pos": [5, 6],
        "veshi": {
            "3,3": {"tip": "detal", "imya": "Ключ от шкафа поста"},
            "9,3": {"tip": "aptechka", "imya": "Аптечка с запасом"},
            "7,7": {"tip": "zapiska", "imya": "Клочок бумаги", "text": "Люк наверх. Дальше сам. Код если спросят — К7."},
            "8,8": {"tip": "oruzhie", "imya": "Разрядник", "uron": 20},
        },
        "vragi": [{"x": 5, "y": 5, "hp": 88, "uron": 13, "name": "Большой робот у люка"}]
    },
]

def risovat_kartu(uroven, px, py):
    setka = uroven["setka"]
    vx, vy = uroven["vihod_pos"]
    for y in range(len(setka)):
        stroka = ""
        for x in range(len(setka[0])):
            if x == px and y == py:
                stroka += IGROK
            elif any(v["x"] == x and v["y"] == y for v in uroven["vragi"]):
                stroka += ROBOT
            else:
                koordinaty = f"{x},{y}"
                if koordinaty in uroven["veshi"]:
                    v = uroven["veshi"][koordinaty]
                    if v["tip"] == "aptechka":
                        stroka += APTECHKA
                    elif v["tip"] == "detal":
                        stroka += DETAL
                    elif v["tip"] == "zapiska":
                        stroka += ZAPISKA
                    elif v["tip"] == "oruzhie":
                        stroka += ORUZHIE
                    else:
                        stroka += POL
                elif x == vx and y == vy:
                    stroka += LUK
                else:
                    stroka += setka[y][x]
        print(stroka)

def boy(inv, hp, vrag):
    print(f"\n!!! РОБОТ: {vrag['name']} !!!")
    
    while hp > 0 and vrag['hp'] > 0:
        ud = sila_udara_po_inventaryu(inv)
        print(f"Твое HP: {hp} | У робота HP: {vrag['hp']} | Твой удар: {ud}")
        print("Что делать? [1] Ударить [2] Лечиться [3] Сбежать")
        vibor = input("Выбор: ")
        
        if vibor == "1":
            sila = sila_udara_po_inventaryu(inv)
            vrag['hp'] -= sila
            print(f"Ты ударил на {sila} урона!")
        elif vibor == "2":
            nashla = False
            for i in range(len(inv)):
                low = inv[i].lower()
                if "аптечк" in low or "бинт" in low:
                    inv.pop(i)
                    hp = min(MAX_ZDOROVIE_IGROKA, hp + LECENIE_APTECHKA)
                    print("Ты полечился!")
                    nashla = True
                    break
            if not nashla:
                print("Нет аптечек!")
                continue
        elif vibor == "3":
            if random.random() > 0.5:
                print("Ты убежал!")
                return hp, False
            else:
                print("Не вышло убежать!")
        
        if vrag['hp'] > 0:
            uron_vraga = max(1, vrag['uron'] + random.randint(-1, 2))
            hp -= uron_vraga
            print(f"Робот попал на {uron_vraga} урона.")
            
    if vrag['hp'] <= 0:
        print("Робот сломался. Идём дальше.")
        return hp, True
    return hp, False

def igra():
    ochistka()
    privetstvie()
    kod_slognosti = vybor_slognosti()
    nazvanie_slognosti = SLOGNOST_UR[kod_slognosti][0]
    input("\nНажми Enter, чтобы начать игру...")

    nom_urovnya = 0
    uroven = json.loads(json.dumps(KARTI_SHABLONY[nom_urovnya]))
    primenit_slognost_k_urovnyu(uroven, kod_slognosti)
    px, py = uroven["start_pos"]
    hp = 100
    inventar = ["Бутерброд"]
    soob = ""

    while True:
        ochistka()
        print(f"\n--- {uroven['nazvanie']} ---")
        print(f"  {uroven['opis']}")
        print(f"Сложность: {nazvanie_slognosti} | HP: {hp} | В сумке: {inventar}")
        print("(w/a/s/d — ход, exit — выход из игры)\n")
        if soob:
            print(f">>> {soob}\n")
            soob = ""
        risovat_kartu(uroven, px, py)

        shag = input("\nКуда: ").strip().lower()

        if shag == "exit":
            break

        dx, dy = 0, 0
        if shag == "w":
            dy = -1
        elif shag == "s":
            dy = 1
        elif shag == "a":
            dx = -1
        elif shag == "d":
            dx = 1
        else:
            soob = "Введи букву: w, a, s, d или exit."
            continue

        nx, ny = px + dx, py + dy
        setka = uroven["setka"]
        if not (0 <= ny < len(setka) and 0 <= nx < len(setka[0])):
            soob = "Туда нельзя - край карты."
            continue

        if setka[ny][nx] == STENA:
            soob = "Там стена!"
            continue

        vrag_na_kletke = None
        for v in uroven["vragi"]:
            if v["x"] == nx and v["y"] == ny:
                vrag_na_kletke = v
                break
        if vrag_na_kletke is not None:
            hp, pobeda = boy(inventar, hp, vrag_na_kletke)
            if hp <= 0:
                print("ТЫ ПРОИГРАЛ...")
                return
            if pobeda:
                uroven["vragi"].remove(vrag_na_kletke)
                px, py = nx, ny
                soob = "Робот отключился. Можно идти."
            else:
                soob = "Ты отошёл. Чтобы пройти, робота надо добить."
            continue

        px, py = nx, ny

        kord = f"{px},{py}"
        if kord in uroven["veshi"]:
            v = uroven["veshi"].pop(kord)
            inventar.append(v["imya"])
            if v["tip"] == "zapiska":
                soob = f"Найдено: {v['imya']}. Текст: {v['text']}"
            elif v["tip"] == "oruzhie":
                soob = f"Подобрано оружие: {v['imya']}. Удар в бою: {sila_udara_po_inventaryu(inventar)}."
            else:
                soob = f"Подобрано: {v['imya']}."

        if [px, py] == uroven["vihod_pos"]:
            nom_urovnya += 1
            if nom_urovnya >= len(KARTI_SHABLONY):
                soob = "Ты выбрался. Игра пройдена."
                ochistka()
                print(soob)
                break
            uroven = json.loads(json.dumps(KARTI_SHABLONY[nom_urovnya]))
            primenit_slognost_k_urovnyu(uroven, kod_slognosti)
            px, py = uroven["start_pos"]
            soob = "Спустился на этаж ниже."

if __name__ == "__main__":
    igra()