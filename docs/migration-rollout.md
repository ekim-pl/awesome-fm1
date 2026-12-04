# Odbiór migracji Awesome FM-1

## Wyniki lokalne z 4 grudnia 2026

Każdy importer uruchomiono osobno na kopii roboczej. Potem ponowiono import na tej samej kopii. Niezależnie pobrano pięć proponowanych lub bieżących pakietów i sprawdzono rozmiar, SHA-256, strukturę FWSC, CRC i zakodowany produkt.

| Projekt | Przed | Po | Produkt | Bajty | Ponowienie |
| --- | --- | --- | --- | ---: | --- |
| ChoralRoot | 0.41 | 0.46 | FM-1_920 | 676628 | bieżący |
| SHRUB | 1.64 | 1.65 | FM-1_901 | 690452 | bieżący |
| SLOOP | 2.8.5 | 2.8.5 | FM-1_900 | 610076 | bieżący |
| SNOOP37 Pro | 2.8.5 | 2.8.5 | SMK-37 Pro_900 | 651233 | bieżący |
| SNOOP37 Elite | 2.8.5 | 2.8.5 | SMK-37 Elite_900 | 651237 | bieżący |

Wszystkie pakiety przeszły walidację, bez odrzuceń w przebiegu na żywo. ChoralRoot zachowuje wersję 0.41 i wydania 0.42–0.46. SHRUB 1.65 ma commit `53cc834` i `dirty: false`. Importer akceptuje także opublikowane kompilacje z `dirty: true`, co obejmuje test. Poprzedni SHRUB pozostaje w historii jako niedostępny po zmianie bajtów pod współdzielonym adresem. Dokładne adresy, identyfikatory, hashe i dowody zawiera [raport importerów](publisher-refresh-report.json).

Przeszły 42 testy jednostkowe, obie walidacje katalogów i budowa strony. Testy obejmują mieszany wynik wydawców, brak patcha, istniejący PR aktualizacji, usunięty załącznik, zmianę danych pod tym samym URL, błędny podpis, niewłaściwy klucz, wygasłą lub cofniętą migawkę, brak danych offline oraz zniknięcie rekordu z jednego źródła.

## Inwentarz i pokrycie

Inwentarz JSONL powstaje przed filtrowaniem katalogu eksperymentalnego. Nagłówek zawiera sumy według źródeł i sekcji, SHA-256 użytych wejść, atrybucję The Firmware Hub i oddzielne sumy dla rekordów, przypisanych aplikacji oraz wariantów. Rekordy zawierają oryginalne dowody i sygnały do przeglądu. Dopasowanie nazwy, repozytorium lub HEAD samo nie zatwierdza wpisu. Warianty pakietów mają własne rozstrzygnięcia. Zniknięty rekord pozostaje w pliku z `present: false`. Zmiany rozstrzygnięcia są zachowywane w `history`.

| Źródło | Rekordy | Rozliczenie |
| --- | ---: | --- |
| The Firmware Hub | 779 | 384 firmware, 1 stock, 7 zarezerwowanych, 116 rekordów SMK, 267 twórców, 4 urządzenia |
| 2bbb | 1140 | 1053 wpisy, 29 wykluczonych, 10 brakujących, 48 narzędzi |
| aroum | 304 | wiersze z sekcji Custom, także bez repozytorium |
| CSV | 529 | wiersze porównania |

Jednoznaczne przypisania obejmują 5 obserwacji wariantów w 4 aplikacjach katalogu. Z 3967 obserwacji wariantów 3962 pozostają bez przypisania, w tym 2502 bez potwierdzonego modelu, 1077 bez jawnego pakietu i 383 oczekujące na weryfikację. Liczba nieprzypisanych rekordów źródłowych wynosi 2324. Dodanie 272 rekordów Hub względem inwentarza formatu 1 wynika z ujęcia metadanych twórców, urządzeń i daty statystyk SMK. Powtórzenie z tej samej pamięci podręcznej dało identyczne bajty i zero zmian względem pierwszego przebiegu formatu 2.

Pierwsza partia wykorzystuje dokładny adres wydania GitHub z rozmiarem lub zgodność SHA-256, rozmiaru i produktu z już zweryfikowanym wydaniem. Dopasowanie mirrora według metadanych nie potwierdza jego dostępności. Pozostałe aplikacje wymagają przypisania wydawcy, konkretnego wariantu i zweryfikowanego pliku albo jawnej decyzji o wyłączeniu. Brak pakietu w źródle oznacza brak jawnego pakietu w danym rekordzie.

## Zgodność Flashera

Sprawdzono [wydany v0.11.1](https://github.com/ekim-pl/android-fm1-flasher/releases/tag/v0.11.1) oraz [commit 07b49466](https://github.com/ekim-pl/android-fm1-flasher/commit/07b494662729e39851d9f7f753b393c49d6b9b9a), z którego zbudowano 0.12.0-nightly.24. Różnice względem głowy gałęzi `firmware-filter-order-0.12.0` w commicie `4c9f6e2` dotyczą dokumentacji i witryny.

Obie rewizje mają preset `awesome-fm1`, domyślnie wyłączony, wskazujący na [główny katalog](https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/catalog.json). The Firmware Hub pozostaje domyślnie włączony. W testach JVM obie wersje zaimportowały trzy wpisy FM-1 i pobrały zweryfikowane pakiety przez `SourceNetwork`. Sprawdzono identyfikator assetu z metadanych tagu GitHub, przekierowanie, dopuszczalny zakres URL SHRUB i parser pakietów klienta. Przy wpisach GitHub pole `pkg` ma wartość `null`, dzięki czemu Flasher wybiera przypięte `repo`, `tag` i `asset`. Dokładny URL pozostaje w indeksie.

v0.11.1 odczytuje osobne wpisy SMK jako nieobsługiwane do pobrania. W badanym 0.12.0 oba wpisy są widoczne w zaimportowanych osobnych katalogach i można pobrać pakiety. Test `InstallPolicy` potwierdził odmowę instalacji SNOOP z komunikatem `install_transition_unsupported` dla zgodnego modelu oraz `install_model_mismatch` dla innego modelu. Zatwierdzone przejście Pro Stock → Pro OPEN przeszło kontrolę polityki. Wyniki dotyczą parsera, transportu i polityki w JVM. Instalacja sprzętowa, przepływ z bazą Androida i zachowanie ustawień po upgrade wymagają testów integracyjnych.

## Bramki wdrożenia

1. **Odświeżanie.** Workflow z `main` jest warunkiem ręcznego przebiegu produkcyjnego. Repozytorium i środowisko `github-pages` nie miały zmiennej `FM1_UPDATE_PRS`, a ustawienie Actions tworzenia PR było wyłączone. Po przeglądzie i scaleniu trzeba potwierdzić ustawienia i przebieg ręczny z raportem oraz artefaktem. Przebieg z pustym patchem powinien zakończyć się bez tworzenia PR. Istniejący otwarty PR aktualizacji pozostaje do przeglądu, nowy patch jest dostępny jako artefakt.
2. **Podpisy.** Brak `FM1_REPO_SIGNING_ENABLED`, `FM1_REPO_FINGERPRINT` i sekretu `FM1_REPO_PRIVATE_KEY` na poziomie repozytorium oraz środowiska `github-pages`. Pages i GitHub Release zwracają HTTP 404 dla `entry.json`. Warunkiem odbioru jest klucz ustanowiony niezależnie od migawki, skonfigurowanie zadania podpisującego, sprawdzenie numeru sekwencyjnego i identycznych bajtów `entry.json` oraz `catalog.json` w Pages i Release. Podpis, manipulację i cofnięcie sekwencji sprawdzono lokalnie na kluczu testowym.
3. **Pozostałe partie.** Domknąć 2324 nieprzypisane rekordy, sprawdzić pokrycie także wobec wcześniejszych presetów, osobno zatwierdzić modele i odtworzyć wynik dla kolejnych migawek źródeł. Testy sprzętowe i CI odświeżania mają własne kryteria odbioru.
4. **Klient i powrót.** Badane rewizje klienta nie rejestrują providera podpisanych repozytoriów. W osobnym repozytorium trzeba wdrożyć [plan integracji](android-fm1-flasher-repository-plan.md), przetestować offline fallback po błędzie sieci, utrzymanie pinów i blokad wycofań oraz upgrade z zapisanym stanem. Przełączenie wymaga pokrycia, pobierania w docelowym wydaniu i zachowania ID `awesome-fm1`, ustawień, ulubionych i zapisanych pakietów. Powrót przywraca poprzedni preset z tym samym ID i resetuje tylko warunkowy stan pobierania. Jeśli trzeba przywrócić starsze rekomendacje w podpisanym feedzie, opublikować nową migawkę z wyższą sekwencją i zachowanymi wycofaniami oraz historią.
