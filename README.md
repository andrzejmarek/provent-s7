# PRO-VENT S7 dla Home Assistant

Integracja umożliwia lokalne sterowanie rekuperatorem PRO-VENT ze sterownikiem S7 (automatyka RC7 Easy). Jest przystosowana do współpracy z **WebManipulatorem PRO-VENT**. Home Assistant pobiera bieżący stan przez jego API WWW, a przez Modbus TCP odczytuje dodatkowe parametry i zapisuje nastawy.

**To niezależna, nieoficjalna integracja. Producent PRO-VENT jej nie autoryzował.** Konfigurację Modbus udostępnioną przez producenta znajdziesz na [stronie PRO-VENT](https://www.pro-vent.pl/sterowanie/modbus/).

## Zgodność

Wersję **0.6.2** sprawdzono na centrali MISTRAL SMART 300 EC z oprogramowaniem sterownika `MS7n211221-1245` i WebManipulatorem `wm230629`, w Home Assistant Core 2026.12.0. Dostępność czujników, bieżącej wydajności i nastaw procentowych zależy od wyposażenia centrali oraz jej oprogramowania.

Home Assistant musi mieć dostęp sieciowy do WebManipulatora. Podczas konfiguracji integracja sprawdza odpowiedź na `POST /api/getdata.php` z polem formularza `variable[]=all`. Sterowanie biegami, wietrzeniem, bypassem i zegarem wymaga również dostępu do Modbus TCP.

## Instalacja i konfiguracja

### Instalacja przez Marketplace

Od Home Assistant 2026.11 Marketplace jest częścią Home Assistant. Instalacja z linku wymaga publicznego repozytorium projektu na GitHubie. Repozytorium projektu znajdziesz pod adresem <https://github.com/andrzejmarek/provent-s7>.

1. W Home Assistant otwórz **Ustawienia → Marketplace** i w prawym górnym rogu wybierz **Dodaj z linku**.
2. Jeśli pojawi się prośba o połączenie z GitHubem, wykonaj kroki wyświetlone przez Marketplace i wróć do Home Assistant.
3. Wklej <https://github.com/andrzejmarek/provent-s7> i wybierz **Dodaj**. Jeśli Marketplace zapyta o typ zawartości, wybierz **Integracja**.
4. Otwórz **PRO-VENT S7** i wybierz **Zainstaluj**. Przy pierwszej instalacji przejdź do konfiguracji centrali. Jeśli Home Assistant poprosi o restart, wykonaj go.
5. Przy przejściu z instalacji ręcznej zachowaj istniejący wpis centrali. Kolejne wersje instaluj w **Ustawienia → Aktualizacje**.

Repozytorium dodane z linku może być instalowane bez zgłoszenia do katalogu. Aby projekt pojawił się w wyszukiwarce Marketplace u wszystkich użytkowników, opiekun projektu zgłasza pull request do <https://github.com/hacs/default>. Marketplace nadal odczytuje plik `hacs.json` z głównego katalogu repozytorium. [Instrukcja Marketplace](https://www.home-assistant.io/integrations/marketplace/#custom-repositories) · [Zgłoszenie do katalogu](https://contributors.home-assistant.io/marketplace/guides/catalog/)

### Instalacja ręczna

Skopiuj katalog `custom_components/provent_s7/` do `config/custom_components/provent_s7/` w Home Assistant i uruchom ponownie Home Assistant.

### Pierwsza konfiguracja centrali

1. Otwórz **Ustawienia → Urządzenia i usługi → Dodaj integrację** i wyszukaj **PRO-VENT S7**.
2. Podaj adres IP lub nazwę hosta WebManipulatora. Domyślne wartości to port WWW **80**, port Modbus TCP **502**, Unit ID **1** i odświeżanie WWW co **5 s**. Możesz je później zmienić w opcji **Zmień konfigurację**.
3. Otwórz kartę **Rekuperator PRO-VENT**. Jeśli centrala udostępnia numer seryjny, integracja dopisze go do nazwy urządzenia.

## Jak integracja komunikuje się z centralą

Wersja testowa 0.6.5b1 wymaga Home Assistant Core 2026.12 lub nowszego. Home Assistant zarządza połączeniem TCP i pokazuje centralę oraz jej Unit ID w **Ustawienia → Łączność → Modbus**. Adres i port pochodzą z istniejącego wpisu PRO-VENT S7.

| Interfejs | Do czego służy | Typowa częstotliwość |
|---|---|---|
| API WWW WebManipulatora | Bieg, tryb, sezon, bypass, rozmrażanie, filtry, czas wietrzenia i temperatury | Jedno wspólne żądanie co 5 s |
| Modbus TCP | Nastawy sterowania, stan wietrzenia i obsługiwane odczyty wydajności | Około 60 s |
| Modbus TCP | Wykryte nastawy procentowe nawiewu i wywiewu dla poszczególnych biegów | Około 5 min |
| Modbus TCP | Diagnostyka oraz opcjonalna kontrola zegara | Zwykle co 15 min |

Przy pierwszym uruchomieniu integracja odczytuje wersję programu i sprawdza adresy
33–48 obu tablic wydajności. Czytelny HR w zakresie 1–99% daje suwak. Rejestr
dostępny tylko przez FC04 daje czujnik. Przycisk **Wykryj funkcje ponownie** ponawia test.
Diagnostyka pokazuje wynik dla każdego adresu: holding (odczyt HR, zapis jeszcze
niesprawdzony), confirmed (zapis potwierdzony), input (tylko IR), readonly (zapis
odrzucony), invalid (wartość poza zakresem) lub unsupported (adres niedostępny).
Nastawy są odczytywane co 5 minut, blokami. Przy całkowitym braku obsługi po wykryciu
pomijany jest cykliczny odczyt tablic procentowych. Po ponownym załadowaniu integracji sprawdzana
jest wersja firmware. Wybór biegu i edycja nastawy wykonują zapis FC06 oraz odczyt
kontrolny FC03. Pierwsze dodanie urządzenia przy ustawieniach domyślnych oraz wykrywanie profili nie wymagają próbnego zapisu.

Test integracyjny z tymczasową konfiguracją HA Core i symulatorami HTTP/TCP:
`python -m unittest discover -s tests` w katalogu projektu w środowisku z Home Assistant Core.

Encja fan udostępnia cztery biegi i stop. Poziomy 25/50/75/100% oznaczają biegi 1–4.
Ustawienia sezonu, automatyki, rodzaju wentylacji, długości wietrzenia i bypassu
są pobierane jednym odczytem HR3–8 co najmniej 60 s od poprzedniego, a stan
wietrzenia z C0. Po przyjęciu polecenia przez centralę HA pokazuje wartość zadaną. Odczyt kontrolny rusza po 0,5 s i w razie potrzeby jest ponawiany. HA koryguje wskazanie po rozbieżności. Odczyty WWW podczas pracy są niezależne od diagnostyki Modbus.

## Harmonogram w HA

Jedynym edytorem godzin jest standardowy Harmonogram w Ustawienia → Urządzenia i usługi → Pomocnicy. W opcjach PRO-VENT wybierz istniejący harmonogram i domyślne biegi w przedziale i poza nim. Poszczególnym blokom możesz przypisać inny bieg, podając np. `gear: 3` w danych dodatkowych. Błędna wartość biegu w bloku wstrzymuje sterowanie na czas bloku.
Włącz harmonogram i wybierz sterowanie ręczne na centrali. Harmonogram
stosuje bieg po zmianie przedziału, po uruchomieniu HA i po powrocie
z automatu lub wietrzenia. Ręczna zmiana biegu obowiązuje do kolejnego
przejścia. Opcja jest domyślnie wyłączona.

## Encje urządzenia

Kolumna odczytu wskazuje źródło stanu po odświeżeniu. API oznacza lokalny WebManipulator. Adresy Modbus są liczone od zera. HR oznacza rejestr nastaw, IR rejestr wejściowy, C cewkę, a BI wejście binarne. Kreska w kolumnie zapisu oznacza encję tylko do odczytu.

| Encja w HA | Co pokazuje lub ustawia | Odczyt | Zapis |
|---|---|---|---|
| Rekuperator PRO-VENT (fan, nazwa urządzenia) | Włączanie i stop oraz biegi 1–4. Poziomy HA 25, 50, 75 i 100% odpowiadają kolejnym biegom. Brak pomiaru obrotów. | API, pierwszy znak `spd` | Modbus HR4 |
| Bieg wentylacji (select) | Wybór Stop albo konkretnego biegu 1–4. Steruje tą samą nastawą co Wentylacja. | API `spd` | Modbus HR4 |
| Aktualny bieg | Numer biegu raportowany przez panel, od 0 do 4. | API `spd` | — |
| Sterowanie wentylacją | Wybór ręcznego lub automatycznego sterowania. | Modbus HR5 | Modbus HR5 |
| Aktywny tryb wentylacji | Tryb zgłoszony przez panel, `manual` lub `auto`. | API, drugi znak `spd` | — |
| Wybór sezonu | Nastawa Lato, Zima lub Automatyczny. | Modbus HR3 | Modbus HR3 |
| Aktualny sezon | Lato lub Zima, również gdy wybór sezonu jest automatyczny. | API, pierwszy znak `sez` | — |
| Rodzaj wentylacji | Tylko wywiew albo nawiew i wywiew. | Modbus HR7 | Modbus HR7 |
| Tryb bypassu | Wyłączony, włączony lub sterowany według temperatury. | Modbus HR8 | Modbus HR8 |
| Bypass otwarty | Stan przepustnicy zgłoszony przez panel. | API, pierwszy znak `bps` | — |
| Rozmrażanie | Czy trwa cykl rozmrażania. | API, pierwszy znak `stn` | — |
| Wietrzenie | Wskazuje aktywne wietrzenie i pozwala je uruchomić lub zakończyć. | Modbus C0 (FC01) | Modbus C0 (FC05) |
| Czas wietrzenia | Wartość HR6 w minutach, edytowalna w zakresie 0–99. Podczas cyklu sterownik może ją zmieniać. | Modbus HR6 | Modbus HR6 |
| Zaprogramowany czas wietrzenia | Liczba minut podana przez panel w znakach 4–5 pola prędkości. Może różnić się od bieżącego HR6. | API `spd` | — |
| Pozostały czas wietrzenia | Minuty ze znaków 6–7, jeśli panel je wysyła. Przy krótkiej odpowiedzi i wyłączonym wietrzeniu pokazuje 0. Podczas wietrzenia bez minut w odpowiedzi jest niedostępny. | API `spd`, pomocniczo Modbus C0 | — |
| Dni do wymiany filtrów | Licznik dni raportowany przez panel. | API `flt` | — |
| Aktywne alarmy i uwagi | Liczba ustawionych bitów alarmowych. Atrybut „komunikaty” wymienia aktywne i rozpoznane flagi. | Modbus IR101–102 oraz BI120–142 | — |
| Stan zatrzymania awaryjnego | Normalna praca, stop awaryjny lub test centrali. | Modbus IR110 | — |
| Pola WebManipulatora | Liczba pól w odpowiedzi. Atrybuty zawierają oryginalne pola i ich wartości. | API `all` | — |
| Mapa odczytów Modbus | Liczba czytelnych pozycji mapy. Atrybuty zawierają surowe odczyty, odrzucone adresy i błąd komunikacji. | Modbus C, BI, HR i IR | — |
| Wydajność nawiewu / Wydajność wywiewu | Bieżące procenty 0–100 z pakietu HA producenta. Każdy kierunek wykrywany osobno. Odczyt co 60 s. Po odrzuceniu adresu ponowna próba następuje przy ponownym wykryciu lub załadowaniu integracji. | Modbus IR2015 / IR2016 | — |
| Dostępność nastaw procentowych | Liczba wykrytych pozycji spośród 16 oraz wynik dla każdego adresu. | Modbus HR/IR33–48 | — |
| Synchronizuj zegar teraz | Jednorazowo uzgadnia dzień tygodnia, godzinę i minutę z lokalnym czasem HA. | Modbus HR0–2 | Modbus HR0–2 |
| Automatyczna synchronizacja zegara | Włącza okresową kontrolę czasu. Domyślnie wyłączona. | Ustawienie w HA | Ustawienie w HA, korekta przez Modbus HR0–2 |
| Wykryj funkcje ponownie | Powtarza wykrywanie profili i odczyt mapy. | API przy odświeżeniu, wykrywanie przez Modbus | — |

#### Temperatury

Każda pozycja w tabeli jest osobnym czujnikiem °C. Wszystkie korzystają z jednego pola API `tmp`. Kolejność odpowiada wierszom i kolumnom ekranu „Stan systemu”. Nawias wskazuje kolumnę ekranu.

| Wiersz panelu | Pierwsza wartość | Druga wartość | Trzecia wartość | Czwarta wartość |
|---|---|---|---|---|
| T1 | T1(A) | T1(B) | T1(C) | T1(D) |
| T2 | T2(A) | T2(B) | T2(C) | T2(D) |
| T3 | T3(A) | T3(B) | T3(C) | T3(D) |

Dla T1(B) i T2(A) atrybut encji podaje odpowiednio czerpnię i wywiew jako wskazówki z instrukcji Cloud Connect. Przypisanie fizycznych czujników w tej centrali pozostaje niepotwierdzone. Wartości +50 i +63°C są przekazywane tak, jak pokazuje je panel. Sam odczyt nie rozstrzyga stanu sondy. Pole `---` daje w HA stan niedostępny.

#### Indywidualne nastawy nawiewu i wywiewu

Każda komórka wskazuje adres Modbus osobnej nastawy. Czytelny HR w zakresie 1–99% daje encję liczbową. Zapis FC06 zostaje potwierdzony odczytem HR. Jeśli sterownik odrzuca funkcję lub adres zapisu, integracja udostępnia odczyt jako sensor. Przy obsłudze wyłącznie IR źródłem sensora jest FC04. Te wartości oznaczają nastawę wentylatora na danym biegu. WebManipulator nie jest używany do ich zapisu ani odczytu.

| Bieg | Tablica 1 nawiew | Tablica 1 wywiew | Tablica 2 nawiew | Tablica 2 wywiew |
|---|---|---|---|---|
| 1 | 33 | 34 | 41 | 42 |
| 2 | 35 | 36 | 43 | 44 |
| 3 | 37 | 38 | 45 | 46 |
| 4 | 39 | 40 | 47 | 48 |

#### Diagnostyka i aktywność

Surowe rejestry mają nazwy z adresem i opisem, np. „HR0 · Minuty zegara”. Ich znaczenie, jednostki i dekodowanie opisuje [mapa rejestrów](MAPA.md). Po wykryciu są domyślnie wyłączone, z wyjątkiem stanu zatrzymania awaryjnego IR110. Wszystkie odczyty pozostają w atrybutach „Mapa odczytów Modbus”. Pojedynczy czujnik można włączyć na liście encji urządzenia. Korzysta ze wspólnego odczytu co 15 minut.

Home Assistant zapamiętuje ustawienia już zarejestrowanych encji. Na starszej instalacji samo ukrycie czujnika nadal pozwala mu publikować stan. Wyłączenie kończy publikowanie nowych stanów tego czujnika i zachowuje jego identyfikator oraz dotychczasową historię. Przed wyłączeniem na używanej instalacji sprawdź odwołania w automatyzacjach, skryptach i pulpitach.

### Nazwa, grafika i diagnostyka

Domyślna nazwa urządzenia to **Rekuperator PRO-VENT (numer seryjny)**. Numer pochodzi z IR150–155. Jeśli odczyt jest niedostępny, HA pokazuje **Rekuperator PRO-VENT**. Główna encja wentylatora nosi nazwę urządzenia. Integracja zachowuje identyfikatory encji przy aktualizacji. Własną nazwę centrali możesz nadać na karcie urządzenia.

Grafiki integracji są dostarczane lokalnie w katalogu `brand/`. Źródła grafiki producenta: [symbol](https://www.pro-vent.pl/wp-content/uploads/2024/08/pro-vent_favicon1.png) i [logotyp](https://www.pro-vent.pl/wp-content/uploads/2026/09/Logo_Pro-Vent.png). HA dobiera logotyp do motywu.

Polecenie **Pobierz diagnostykę** w menu wpisu integracji eksportuje stan komunikacji i wykryte funkcje. Raport pomija adres IP, numer seryjny i wartości surowej odpowiedzi WWW. Bieżące dane serwisowe są nadal dostępne w atrybutach encji diagnostycznych. Historia przechowuje ich liczniki, pomijając pełne kopie odpowiedzi WWW i mapy rejestrów.

## Zegar centrali

Na karcie urządzenia przycisk **Synchronizuj zegar teraz** porównuje dzień tygodnia, godzinę i minutę z lokalnym czasem Home Assistant. Modbus odczytuje HR0–2 (FC03), zapisuje tylko różniące się pola (FC06) i sprawdza wynik odczytem. Sterownik operuje na tygodniu, bez daty kalendarzowej. Przełącznik **Automatyczna synchronizacja zegara** jest początkowo wyłączony. Włączenie sprawdza zegar od razu. Potem kontrola następuje po uruchomieniu integracji i podczas okresowego odczytu diagnostycznego, zwykle co 15 minut.

## Licencja i materiały producenta

Kod integracji jest udostępniony na [licencji MIT](LICENSE). Copyright © 2026 Andrzej Marek. Możesz go używać, modyfikować i rozpowszechniać, także komercyjnie. W kopiach kodu lub jego istotnych częściach zachowaj informację o prawach autorskich i treść licencji. Licencja na kod nie obejmuje znaków towarowych, grafik ani dokumentacji producenta.

**Materiały PRO-VENT:** nazwa, symbol i logotyp identyfikują producenta obsługiwanego urządzenia. Źródła grafik podano powyżej. Dokumentację techniczną publikuje producent na [stronie PRO-VENT](https://www.pro-vent.pl/dokumentacja/).
