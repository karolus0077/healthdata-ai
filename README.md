# HealthData AI Autonomous Edition
1. Utwórz publiczne repozytorium healthdata-ai z gałęzią main.
2. Rozpakuj ZIP i prześlij zawartość, w tym ukryty katalog .github. Najprościej użyć GitHub Desktop lub git. Nie przesyłaj samego ZIP.
3. Settings > Pages > Source > GitHub Actions.
4. Actions > Aktualizacja HealthData AI > Run workflow > main. Jeżeli pierwszy push uruchomił workflow przed konfiguracją Pages, uruchom go ponownie.
5. Po sukcesie otwórz adres z zadania deploy lub Settings > Pages.
Automat działa codziennie o 05:23 UTC i przy push do main. GitHub może opóźniać harmonogram lub wyłączyć go po 60 dniach braku aktywności repozytorium. Sprawdzaj Actions. Nieudany import nie publikuje nowej wersji. Publiczny portal nie wymaga kluczy API ani Supabase. Nie jest komercyjnym SaaS; obowiązują zasady GitHub Pages i licencje danych WDI.
Pierwsza wersja: siedem wskaźników WDI, dziewięć krajów, lata od 2000, filtry, wykres, raport opisowy, CSV i druk PDF. Daty aktualizacji są datami zbioru WDI, nie poszczególnych obserwacji. Brak kont użytkowników i archiwum raportów, adaptery pozostałych źródeł planowane. Dane nie są dołączone; pierwszy udany import je wygeneruje.
