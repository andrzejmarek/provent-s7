"""Diagnostic register labels from the project S7 register map."""

# Table, address, word count, label, encoding, meanings, unit
REGISTERS = (
    ('HR', 0, 1, 'Minuty zegara', 'raw', (), 'min'),
    ('HR', 1, 1, 'Godzina zegara', 'raw', (), 'h'),
    ('HR', 2, 1, 'Dzień tygodnia', 'raw', ('Poniedziałek', 'Wtorek', 'Środa', 'Czwartek', 'Piątek', 'Sobota', 'Niedziela'), ''),
    ('HR', 3, 1, 'Sezon zadany', 'raw', ('Lato', 'Zima', 'Auto'), ''),
    ('HR', 4, 1, 'Bieg zadany', 'raw', ('Stop', 'Bieg 1', 'Bieg 2', 'Bieg 3', 'Bieg 4'), ''),
    ('HR', 5, 1, 'Sterowanie wentylacją', 'raw', ('Ręczne', 'Automatyczne'), ''),
    ('HR', 6, 1, 'Czas wietrzenia', 'raw', (), 'min'),
    ('HR', 7, 1, 'Wybór wentylatorów', 'raw', ('Sam wywiew', 'Nawiew i wywiew'), ''),
    ('HR', 8, 1, 'Sterowanie bypassem', 'raw', ('Zamknięty', 'Otwarty', 'Automatyczny'), ''),
    ('HR', 9, 1, 'Tryb GWC', 'raw', ('Wyłączony', 'Włączony', 'Automatyczny'), ''),
    ('HR', 10, 1, 'Temperatura zadana sekcji wtórnej', 'raw', (), '°C'),
    ('HR', 11, 1, 'Sterowanie sekcją wtórną', 'raw', ('Wyłączona', 'Ręczne', 'Automatyczne'), ''),
    ('HR', 12, 1, 'Poziom Clean R', 'raw', ('Wyłączona', 'Normalna (ręcznie: włączona)', 'Silna (ręcznie: włączona)', 'Ultra (ręcznie: włączona)'), ''),
    ('HR', 13, 1, 'Próg PM10 filtracji normalnej', 'raw', (), 'µg/m³'),
    ('HR', 14, 1, 'Próg PM10 filtracji silnej', 'raw', (), 'µg/m³'),
    ('HR', 15, 1, 'Jonizacja dzienna', 'raw', ('Ciągła', '15 min pracy / 30 min przerwy', '30 min pracy / 30 min przerwy', 'Wyłączona'), ''),
    ('HR', 16, 1, 'Jonizacja nocna', 'raw', ('Ciągła', '15 min pracy / 30 min przerwy', '30 min pracy / 30 min przerwy', 'Wyłączona'), ''),
    ('IR', 4, 1, 'Bieg zadany (FC04)', 'raw', ('Stop', 'Bieg 1', 'Bieg 2', 'Bieg 3', 'Bieg 4'), ''),
    ('IR', 100, 1, 'Informacje', 'raw', (), ''),
    ('IR', 101, 1, 'Alarmy', 'raw', (), ''),
    ('IR', 102, 1, 'Alarmy i uwagi', 'raw', (), ''),
    ('IR', 103, 1, 'Filtry', 'raw', (), ''),
    ('IR', 104, 1, 'Temperatura sekcji wtórnej', 'temp', (), ''),
    ('IR', 105, 1, 'Moc sekcji wtórnej', 'raw', (), '%'),
    ('IR', 106, 1, 'Ocena powietrza za filtrem', 'raw', ('Zanieczyszczone', 'Czyste, jonizacja wyłączona', 'Czyste, jonizacja włączona'), ''),
    ('IR', 107, 1, 'PM10', 'raw', (), 'µg/m³'),
    ('IR', 108, 1, 'PM2.5', 'raw', (), 'µg/m³'),
    ('IR', 109, 1, 'PM1', 'raw', (), 'µg/m³'),
    ('IR', 110, 1, 'Stan zatrzymania awaryjnego', 'raw', ('Normalna praca', 'Stop awaryjny', 'Test centrali'), ''),
    ('IR', 111, 1, 'Kod ostatniego zatrzymania', 'raw', (), ''),
    ('IR', 120, 1, 'Temperatura kanału 120', 'temp', (), ''),
    ('IR', 121, 1, 'Temperatura kanału 121', 'temp', (), ''),
    ('IR', 122, 1, 'Temperatura kanału 122', 'temp', (), ''),
    ('IR', 123, 1, 'Temperatura kanału 123', 'temp', (), ''),
    ('IR', 124, 1, 'Temperatura kanału 124', 'temp', (), ''),
    ('IR', 125, 1, 'Temperatura kanału 125', 'temp', (), ''),
    ('IR', 126, 1, 'Temperatura kanału 126', 'temp', (), ''),
    ('IR', 127, 1, 'Temperatura kanału 127', 'temp', (), ''),
    ('IR', 128, 1, 'Temperatura kanału 128', 'temp', (), ''),
    ('IR', 129, 1, 'Temperatura kanału 129', 'temp', (), ''),
    ('IR', 130, 1, 'Temperatura kanału 130', 'temp', (), ''),
    ('IR', 131, 1, 'Temperatura kanału 131', 'temp', (), ''),
    ('IR', 150, 6, 'Numer seryjny', 'text', (), ''),
    ('IR', 160, 7, 'Wersja sterownika', 'text', (), ''),
    ('C', 0, 1, 'Wietrzenie', 'raw', (), ''),
    ('C', 1, 1, 'Strefa', 'raw', (), ''),
    ('C', 2, 1, 'Pomiar ciągły Clean R', 'raw', (), ''),
    ('C', 3, 1, 'Tarcza antysmogowa', 'raw', (), ''),
    ('C', 5, 1, 'Test po awaryjnym stopie', 'raw', ('Praca lub test', 'Stop awaryjny'), ''),
    ('BI', 100, 1, 'Clean R w trybie ręcznym', 'raw', (), ''),
    ('BI', 101, 1, 'Zegar wymaga ustawienia', 'raw', (), ''),
    ('BI', 102, 1, 'Zbliża się wymiana filtrów', 'raw', (), ''),
    ('BI', 103, 1, 'Okap aktywny', 'raw', (), ''),
    ('BI', 104, 1, 'Kominek aktywny', 'raw', (), ''),
    ('BI', 105, 1, 'Pusty dom aktywny', 'raw', (), ''),
    ('BI', 106, 1, 'Sugestia zmiany sezonu', 'raw', (), ''),
    ('BI', 107, 1, 'Antysmog wymusza wydajność', 'raw', (), ''),
    ('BI', 108, 1, 'Brak łączności z Clean R', 'raw', (), ''),
    ('BI', 120, 1, '05 • Rozmrażanie trwa zbyt długo', 'raw', (), ''),
    ('BI', 121, 1, '06 • Awaryjne rozmrażanie wymiennika', 'raw', (), ''),
    ('BI', 122, 1, '08 • Czujnik rozmrażania zbyt zimny przy wyłączonym nawiewie', 'raw', (), ''),
    ('BI', 123, 1, '09 • Temperatura A0', 'raw', (), ''),
    ('BI', 124, 1, '10 • Temperatura A1', 'raw', (), ''),
    ('BI', 125, 1, '12 • Temperatura A3', 'raw', (), ''),
    ('BI', 126, 1, '13 • Temperatura A4', 'raw', (), ''),
    ('BI', 127, 1, '14 • Temperatura kanału A (oznaczenie w PDF)', 'raw', (), ''),
    ('BI', 128, 1, '17 • Brak przepływu nawiewnego', 'raw', (), ''),
    ('BI', 129, 1, '18 • Brak przepływu wywiewnego', 'raw', (), ''),
    ('BI', 130, 1, '19 • Przekroczony spręż', 'raw', (), ''),
    ('BI', 131, 1, '07 • Temperatura nie rośnie przy rozmrażaniu', 'raw', (), ''),
    ('BI', 132, 1, '15 • Temperatura A6', 'raw', (), ''),
    ('BI', 133, 1, '11 • Temperatura A2', 'raw', (), ''),
    ('BI', 134, 1, '16 • Temperatura A7', 'raw', (), ''),
    ('BI', 135, 1, '01 • Awaryjne rozmrażanie nagrzewnicy wodnej', 'raw', (), ''),
    ('BI', 136, 1, '22 • Zamarznięty wymiennik', 'raw', (), ''),
    ('BI', 137, 1, '23 • Sterowanie nagrzewnicą wstępną', 'raw', (), ''),
    ('BI', 138, 1, 'Blokada wersji demo wkrótce', 'raw', (), ''),
    ('BI', 139, 1, 'Pilna wymiana filtrów', 'raw', (), ''),
    ('BI', 140, 1, 'Wymiana filtra nawiewnego', 'raw', (), ''),
    ('BI', 141, 1, 'Wymiana filtra wywiewnego', 'raw', (), ''),
    ('BI', 142, 1, 'Komunikat na panelu Clean R', 'raw', (), ''),
    ('BI', 160, 1, 'Sezon sugerowany', 'raw', ('Zima', 'Lato'), ''),
    ('BI', 161, 1, 'Położenie bypassu', 'raw', ('Zamknięty', 'Otwarty'), ''),
    ('BI', 162, 1, 'Stan GWC', 'raw', (), ''),
    ('BI', 163, 1, 'Praca sekcji wtórnej', 'raw', (), ''),
)

# Later S7 revisions also publish the native weekly schedule.
REGISTERS += (
    ("HR", 17, 1, "Program dobowy · bieg niski", "raw", (), ""),
    ("HR", 18, 1, "Program dobowy · bieg wysoki", "raw", (), ""),
    ("HR", 19, 1, "Program dobowy · temperatura niska", "raw", (), "°C"),
    ("HR", 20, 1, "Program dobowy · temperatura wysoka", "raw", (), "°C"),
)
for start, count, label in (
    (1000, 24, "Wentylacja · program 1"),
    (1024, 24, "Wentylacja · program 2"),
    (1048, 7, "Programy dni tygodnia"),
    (1056, 24, "Temperatura · program 1"),
    (1080, 24, "Temperatura · program 2"),
):
    REGISTERS += (("C", start, count, label, "schedule", (), ""),)

# Read the input-table alias when a device rejects the primary function.
FUNCTIONS = {"HR": 3, "IR": 4, "C": 1, "BI": 2}


def decode_register(row, words):
    table, _, _, _, encoding, meanings, _ = row
    value = words[0]
    if encoding == "schedule":
        if row[1] == 1048:
            return " ".join(str(bit + 1) for bit in words)
        return " ".join(f"{hour:02d}" for hour, bit in enumerate(words) if bit) or "Brak wysokich progów"
    if encoding == "text":
        return b"".join(w.to_bytes(2, "big") for w in words).decode("ascii", "replace").strip("\x00 ")
    if encoding == "temp":
        signed = value if value < 32768 else value - 65536
        return signed / 2 if -126 <= signed <= 126 else None
    if value < len(meanings):
        return meanings[value]
    if table in ("C", "BI"):
        return "Aktywny" if value else "Nieaktywny"
    return value


async def read_registers(client, unsupported):
    from .client import ModbusError

    result = {}

    async def block(rows):
        table, start, *_ = rows[0]
        end = rows[-1][1] + rows[-1][2]
        try:
            values = await client.request(FUNCTIONS[table], start, end - start)
        except ModbusError as exc:
            if exc.code not in (1, 2):
                raise
            if len(rows) == 1:
                alias = {"HR": 4, "C": 2}.get(table)
                if alias is not None:
                    try:
                        result[f"{table}{start}"] = await client.request(alias, start, end - start)
                        return
                    except ModbusError as alias_error:
                        if alias_error.code not in (1, 2):
                            raise
                unsupported.add(f"{table}{start}")
                return
            mid = len(rows) // 2
            await block(rows[:mid])
            await block(rows[mid:])
            return
        for row in rows:
            offset = row[1] - start
            result[f"{table}{row[1]}"] = values[offset:offset + row[2]]

    rows = []
    for row in REGISTERS:
        if f"{row[0]}{row[1]}" in unsupported:
            continue
        if rows and (rows[-1][0] != row[0] or rows[-1][1] + rows[-1][2] != row[1]):
            await block(rows)
            rows = []
        rows.append(row)
    if rows:
        await block(rows)
    return result
