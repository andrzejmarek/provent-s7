# PRO-VENT S7 · MS7n211221-1245

Profil według [mapy producenta z 15.03.2021](https://web.archive.org/web/20220930155339id_/https://www.pro-vent.pl/wp-content/uploads/2022/03/opis-rejestrow-modbus-s7.pdf). Adresy liczone od zera. Dostępność funkcji zależy od wyposażenia. IR4 to dodatkowy odczyt kontrolny biegu przez FC04.

## HR

| Adres | Nazwa | Wartości | Wyposażenie |
|---|---|---|---|
| HR0 | Minuty zegara | 0–60 według tabeli producenta | standard |
| HR1 | Godzina zegara | 0–23 | standard |
| HR2 | Dzień tygodnia | 0 poniedziałek … 6 niedziela | standard |
| HR3 | Sezon zadany | 0 lato · 1 zima · 2 auto | standard |
| HR4 | Bieg zadany | 0 stop · biegi 1–4 | standard |
| HR5 | Sterowanie wentylacją | 0 ręczne · 1 automatyczne | standard |
| HR6 | Czas wietrzenia | Nastawa 0–99 min | standard |
| HR7 | Wybór wentylatorów | 0 wywiew · 1 oba wentylatory | standard |
| HR8 | Sterowanie bypassem | 0 zamknięty · 1 otwarty · 2 wg temperatury | bypass |
| HR9 | Tryb GWC | 0 wyłączony · 1 włączony · 2 wg temperatury | GWC |
| HR10 | Temperatura zadana sekcji wtórnej | 4–35 °C | nagrzewnica/chłodnica wtórna |
| HR11 | Sterowanie sekcją wtórną | 0 wyłączona · 1 ręczne · 2 automatyczne | nagrzewnica/chłodnica wtórna |
| HR12 | Poziom Clean R | Automat: 0 wył., 1 normalny, 2 silny, 3 ultra. Ręcznie: 0 wył., 1–3 włączony. | Clean R |
| HR13 | Próg PM10 filtracji normalnej | 6–60 µg/m³ | Clean R |
| HR14 | Próg PM10 filtracji silnej | 2–5 µg/m³ | Clean R |
| HR15 | Jonizacja dzienna | 0 ciągła · 1 cykl 15/30 min · 2 cykl 30/30 min · 3 wył. | Clean R |
| HR16 | Jonizacja nocna | 0 ciągła · 1 cykl 15/30 min · 2 cykl 30/30 min · 3 wył. | Clean R |

## IR

| Adres | Nazwa | Wartości | Wyposażenie |
|---|---|---|---|
| IR4 | Bieg zadany (FC04) | 0 stop · biegi 1–4 | standard |
| IR100 | Informacje | Maska bitowa; powiązane wejścia BI 100–107 | standard |
| IR101 | Alarmy | Maska bitowa; powiązane wejścia BI 120–135 | standard |
| IR102 | Alarmy i uwagi | Maska bitowa; powiązane wejścia BI 136–141 | standard |
| IR103 | Filtry | Bez presostatów: licznik do wymiany. Z presostatami: 0 OK, 1 nawiew, 2 wywiew, 3 oba. | standard |
| IR104 | Temperatura sekcji wtórnej | Słowo ze znakiem × 0,5 °C; zakres −63…63 °C | nagrzewnica/chłodnica wtórna |
| IR105 | Moc sekcji wtórnej | 0–100% | nagrzewnica/chłodnica wtórna |
| IR106 | Ocena powietrza za filtrem | 0 zanieczyszczone · 1 czyste, jonizacja wył. · 2 czyste, jonizacja wł. | Clean R |
| IR107 | PM10 | 0–999 µg/m³; 1000 stabilizacja. Wymaga C2 i zakończenia pomiaru; zalecany odstęp ≥15 min. | Clean R |
| IR108 | PM2.5 | 0–999 µg/m³; 1000 stabilizacja. Wymaga C2 i zakończenia pomiaru; zalecany odstęp ≥15 min. | Clean R |
| IR109 | PM1 | 0–999 µg/m³; 1000 stabilizacja. Wymaga C2 i zakończenia pomiaru; zalecany odstęp ≥15 min. | Clean R |
| IR110 | Stan zatrzymania awaryjnego | 0 praca · 1 stop awaryjny · 2 test | standard |
| IR111 | Kod ostatniego zatrzymania | Aktualna przyczyna wyłącznie przy IR110 = 1 | standard |
| IR120–131 | Temperatury kanałów serwisowych | int16 × 0,5 °C. −32768 oznacza brak czujnika. | Odczyt FC04 potwierdzony na tej centrali. |
| IR150–155 | Numer seryjny | Dwa znaki na słowo, starszy bajt pierwszy | standard |
| IR160–166 | Wersja sterownika | Dwa znaki na słowo, starszy bajt pierwszy | standard |

## C

| Adres | Nazwa | Wartości | Wyposażenie |
|---|---|---|---|
| C0 | Wietrzenie | 0 koniec · 1 start; odczyt oznacza aktywność | standard |
| C1 | Strefa | 0 wył. · 1 wł. | strefa |
| C2 | Pomiar ciągły Clean R | 0 wył. · 1 wł.; powiązane IR107–109 | Clean R |
| C3 | Tarcza antysmogowa | 0 wył. · 1 wł. | Clean R |
| C5 | Test po awaryjnym stopie | Odczyt: 1 stop. Zapis dowolnego bitu w stanie stop uruchamia procedurę testową. | standard |

## BI

| Adres | Nazwa | Wartości | Wyposażenie |
|---|---|---|---|
| BI100 | Clean R w trybie ręcznym | 0 nieaktywne · 1 aktywne | standard |
| BI101 | Zegar wymaga ustawienia | 0 nieaktywne · 1 aktywne | standard |
| BI102 | Zbliża się wymiana filtrów | 0 nieaktywne · 1 aktywne | standard |
| BI103 | Okap aktywny | 0 nieaktywne · 1 aktywne | standard |
| BI104 | Kominek aktywny | 0 nieaktywne · 1 aktywne | standard |
| BI105 | Pusty dom aktywny | 0 nieaktywne · 1 aktywne | standard |
| BI106 | Sugestia zmiany sezonu | 0 nieaktywne · 1 aktywne | standard |
| BI107 | Antysmog wymusza wydajność | 0 nieaktywne · 1 aktywne | standard |
| BI108 | Brak łączności z Clean R | 0 nieaktywne · 1 aktywne | Clean R |
| BI120 | 05 • Rozmrażanie trwa zbyt długo | 0 nieaktywne · 1 aktywne | standard |
| BI121 | 06 • Awaryjne rozmrażanie wymiennika | 0 nieaktywne · 1 aktywne | standard |
| BI122 | 08 • Czujnik rozmrażania zbyt zimny przy wyłączonym nawiewie | 0 nieaktywne · 1 aktywne | standard |
| BI123 | 09 • Temperatura A0 | 0 nieaktywne · 1 aktywne | standard |
| BI124 | 10 • Temperatura A1 | 0 nieaktywne · 1 aktywne | standard |
| BI125 | 12 • Temperatura A3 | 0 nieaktywne · 1 aktywne | standard |
| BI126 | 13 • Temperatura A4 | 0 nieaktywne · 1 aktywne | standard |
| BI127 | 14 • Temperatura kanału A (oznaczenie w PDF) | 0 nieaktywne · 1 aktywne | standard |
| BI128 | 17 • Brak przepływu nawiewnego | 0 nieaktywne · 1 aktywne | standard |
| BI129 | 18 • Brak przepływu wywiewnego | 0 nieaktywne · 1 aktywne | standard |
| BI130 | 19 • Przekroczony spręż | 0 nieaktywne · 1 aktywne | standard |
| BI131 | 07 • Temperatura nie rośnie przy rozmrażaniu | 0 nieaktywne · 1 aktywne | standard |
| BI132 | 15 • Temperatura A6 | 0 nieaktywne · 1 aktywne | standard |
| BI133 | 11 • Temperatura A2 | 0 nieaktywne · 1 aktywne | standard |
| BI134 | 16 • Temperatura A7 | 0 nieaktywne · 1 aktywne | standard |
| BI135 | 01 • Awaryjne rozmrażanie nagrzewnicy wodnej | 0 nieaktywne · 1 aktywne | standard |
| BI136 | 22 • Zamarznięty wymiennik | 0 nieaktywne · 1 aktywne | standard |
| BI137 | 23 • Sterowanie nagrzewnicą wstępną | 0 nieaktywne · 1 aktywne | standard |
| BI138 | Blokada wersji demo wkrótce | 0 nieaktywne · 1 aktywne | standard |
| BI139 | Pilna wymiana filtrów | 0 nieaktywne · 1 aktywne | standard |
| BI140 | Wymiana filtra nawiewnego | 0 nieaktywne · 1 aktywne | standard |
| BI141 | Wymiana filtra wywiewnego | 0 nieaktywne · 1 aktywne | standard |
| BI142 | Komunikat na panelu Clean R | 0 nieaktywne · 1 aktywne | standard |
| BI160 | Sezon sugerowany | 0 zima · 1 lato | standard |
| BI161 | Położenie bypassu | 0 zamknięty · 1 otwarty | bypass |
| BI162 | Stan GWC | 0 wył. · 1 wł. | GWC |
| BI163 | Praca sekcji wtórnej | 0 wył. · 1 wł. | nagrzewnica/chłodnica wtórna |

Opis temperatur pochodzi z [mapy producenta v6.1](https://www.pro-vent.pl/wp-content/uploads/2022/03/opis-rejestrow-modbus-s7.pdf).
