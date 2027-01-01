#!/usr/bin/env python3
"""Tests of l10n_language.py: layers and overriding, what is found in each language, and correct texts that must stay quiet."""
import contextlib, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_language as ll
import project_book as pb

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


topics = lambda text, loc: [t for _, t, _ in ll.look(text, loc)]
quiet = {"run": io.StringIO()}

# ---- a fault for each language, and the same thing said well
FOUND = [("vi-VN", "Tệp đã được xóa bởi hệ thống", "passive", "Hệ thống đã xóa tệp"), ("vi-VN", "Bạn có thể đổi mật khẩu của bạn", "person", "Bạn có thể đổi mật khẩu"), ("vi-VN", "Bạn chắc chưa ?", "space", "Bạn chắc chưa?"), ("vi-VN", "Lu\u031bu thay đo\u0302\u0309i", "form", "Lưu thay đổi"),
         ("de-DE", "Software Update verfügbar", "compound", "Software-Update verfügbar"), ("de-DE", "Finden wir dein Lieblingsbuch!", "invitation", "Lass uns dein Lieblingsbuch finden!"), ("de-DE", 'Tippe auf "Weiter"', "quotes", "Tippe auf „Weiter“"), ("de-DE", "Die Durchführung der Aktualisierung der Anwendung läuft an, Einstellung folgt", "nouns", "Die App wird aktualisiert"),
         ("fr-FR", "Prêt!", "space", "Prêt\u202f!"), ("fr-FR", "Sauver les modifications", "anglicism", "Enregistrer les modifications"),
         ("ja-JP", "あなたの設定", "person", "設定"), ("ja-JP", "ﾌｧｲﾙを開く", "width", "ファイルを開く"), ("ja-JP", "保存しました.", "marks", "保存しました。"), ("ja-JP", "色を変更することができます。", "translationese", "色を変更できます。"),
         ("ko-KR", "당신의 계정", "person", "내 계정"), ("ko-KR", "{name}을 삭제할까요?", "particle", "{name} 항목을 삭제할까요?"), ("ko-KR", "관리자에 의해 삭제됨", "translationese", "관리자가 삭제함"),
         ("zh-CN", "保存成功!", "marks", "保存成功！"), ("zh-CN", "軟體更新", "script", "软件更新"), ("zh-TW", "软件更新", "script", "軟體更新"), ("zh-TW", "軟體的默认值", "words", "軟體的預設值"), ("zh-Hans-SG", "正在进行更新", "translationese", "正在更新"), ("zh-CN", "请 稍候", "marks", "请稍候"),
         ("th-TH", "บันทึกแล้ว ่", "clusters", "บันทึกแล้ว"), ("th-TH", "ทำการบันทึก", "translationese", "บันทึก"), ("th-TH", "บันทึกเสร็จสิ้นแล้วครับ.", "space", "บันทึกเสร็จสิ้นแล้ว"),
         ("id-ID", "Masukkan sandi anda", "person", "Masukkan sandi Anda"), ("id-ID", "3 file-file dihapus", "plural", "3 file dihapus"),
         ("es-ES", "Listo?", "marks", "¿Listo?"), ("es-ES", "Guardado!", "marks", "¡Guardado!"), ("es-ES", "Abierto el Lunes", "capitals", "Abierto el lunes"), ("es-MX", "Reinicia el ordenador", "words", "Reinicia la computadora"),
         ("pt-BR", "Abrir o ficheiro", "words", "Abrir o arquivo"), ("pt-PT", "Toque na tela", "words", "Toque no ecrã"),
         ("ar-EG", "هل أنت متأكد?", "marks", "هل أنت متأكد؟"), ("ar-SA", "قم بحفظ الملف", "translationese", "احفظ الملف"), ("ar-SA", "بقي 5 من ١٠", "digits", "بقي 5 من 10"),
         ("nl-NL", "Software update beschikbaar", "compound", "Software-update beschikbaar"), ("nl", "Reis naar Ijsland", "capitals", "Reis naar IJsland"), ("nl", "Bestand succesvol opgeslagen", "translationese", "Bestand opgeslagen"),
         ("ru-RU", 'Нажмите "Далее"', "quotes", "Нажмите «Далее»"), ("ru", "Соxранить файл", "script", "Сохранить файл"), ("ru", "Проверьте, что Вы вошли", "address", "Проверьте, что вы вошли"), ("ru", "Файл является пустым", "translationese", "Файл пуст"),
         ("hi-IN", "ा फ़ाइल सेव करें", "clusters", "फ़ाइल सेव करें"), ("hi", "व्यवस्थापक के द्वारा हटाया गया", "translationese", "व्यवस्थापक ने हटाया"),
         ("fi-FI", "Avaa {name}n asetukset", "case", "Avaa asetukset: {name}"), ("fi", "Käyttäjän toimesta poistettu", "translationese", "Käyttäjä poisti"), ("fi", "Ohjelmisto päivitys saatavilla", "compound", "Ohjelmistopäivitys saatavilla"),
         ("it-IT", "Perche non funziona", "form0", "Perché non funziona"), ("it", "Ti serve piu spazio", "accents", "Ti serve più spazio"), ("it", "File salvato con successo", "translationese", "File salvato"),
         ("sl-SI", "Preneseno 50%", "space", "Preneseno 50 %"), ("sl", "Izbrisano s strani skrbnika", "translationese", "Izbrisal skrbnik"),
         ("hr-HR", "Izbrisano od strane administratora", "translationese", "Izbrisao administrator"), ("hr", "Opšte postavke", "words", "Opće postavke"),
         ("uz-UZ", "O'chirish", "letters", "Oʻchirish"), ("uz", "3 ta fayllar", "number", "3 ta fayl"), ("uz", "Сақлаш", "script", "Saqlash"), ("uz", "{name}ni ochish", "case", "Ochish: {name}"),
         ("fr-CA", "Prêt\u202f!", "space", "Prêt!"), ("pt", "Arquivo salvo com sucesso", "translationese", "Arquivo salvo"),
         ("en-US", "1 files deleted", "plural", "1 file deleted"), ("en-US", "3 file deleted", "plural", "3 files deleted"), ("en", "Delete file(s)?", "plural", "Delete files?"), ("en-US", "Changes saved successfully", "translationese", "Changes saved"), ("en-GB", "Choose a color", "words", "Choose a colour"), ("en-US", "Choose a colour", "words", "Choose a color"),
         ("vi-VN", "Xóa 3 các ảnh?", "plural", "Xóa 3 ảnh?"), ("vi-VN", "Xóa tệp(s)", "plural", "Xóa tệp"),
         ("de-DE", "Email eingeben", "email", "E-Mail eingeben"), ("de-DE", "Email-Adresse", "email", "E-Mail-Adresse"), ("de-DE", "Akku: 80%", "space", "Akku: 80\u00a0%"), ("de-DE", "Datei erfolgreich gelöscht", "translationese", "Datei gelöscht"),
         ("ja-JP", "後で確認して下さい", "kana", "後で確認してください"), ("ja-JP", "保存出来ません", "kana", "保存できません"),
         ("ko-KR", "알수 없는 오류", "dependent", "알 수 없는 오류"), ("ko-KR", "취소할 수있습니다", "dependent0", "취소할 수 있습니다"), ("ko-KR", "삭제되어집니다", "translationese", "삭제됩니다"),
         ("zh-CN", "正在加载...", "ellipsis", "正在加载…"), ("zh-CN", '点击"继续"', "quotes", "点击“继续”"), ("zh-TW", "點選“繼續”", "quotes", "點選「繼續」"), ("zh-CN", "请先登陆", "words", "请先登录"), ("zh-TW", "屏幕亮度", "words", "螢幕亮度"),
         ("id-ID", "File akan di hapus", "di", "File akan dihapus"), ("id", "Ketuk disini", "di", "Ketuk di sini"), ("id", "Foto berhasil disimpan", "translationese", "Foto disimpan"),
         ("es-ES", "Guardado con éxito", "translationese", "Guardado"), ("es-ES", "Batería: 80%", "space", "Batería: 80\u00a0%"),
         ("it-IT", "Elimina 3 files", "plural", "Elimina 3 file"), ("it", "Si è sicuri di voler uscire?", "translationese", "Uscire?"),
         ("ar-SA", "هل تريد الحذف ؟", "space", "هل تريد الحذف؟"), ("ar-SA", "حذف الملف نهائیا", "letters", "حذف الملف نهائيا"), ("ar", "تم حذف الملف من قبل المدير", "translationese", "حذف المدير الملف"), ("ar", "تم الحفظ بنجاح", "translationese", "تم الحفظ"), ("ar", "حفـــظ", "shaping", "حفظ"),
         ("fa-IR", "حذف شود?", "marks", "حذف شود؟"), ("fa-IR", "رمز عبور يکسان نیست", "letters", "رمز عبور یکسان نیست"), ("fa-IR", "٤ عکس", "digits", "۴ عکس"), ("fa-IR", "۴ عکس از 10", "digits", "۴ عکس از ۱۰"), ("fa-IR", "حساب حذف می شود", "halfspace", "حساب حذف می\u200cشود"), ("fa-IR", "عکس ها", "halfspace", "عکس\u200cها"), ("fa-IR", "حذف نمیشود", "halfspace", "حذف نمی\u200cشود"), ("fa-IR", "حذف شده توسط مدیر", "translationese", "مدیر حذف کرد"), ("fa-IR", "با موفقیت ذخیره شد", "translationese", "ذخیره شد"),
         ("ur-PK", "فائل محفوظ ہو گئی.", "marks", "فائل محفوظ ہو گئی۔"), ("ur-PK", "حذف کریں?", "marks", "حذف کریں؟"), ("ur-PK", "فائل محفوظ كریں", "letters", "فائل محفوظ کریں"), ("ur-PK", "٣ تصاویر", "digits", "3 تصاویر"), ("ur-PK", "تبدیلیاں محفوظ کرو", "address", "تبدیلیاں محفوظ کریں"), ("ur-PK", "کامیابی سے محفوظ ہو گیا", "translationese", "محفوظ ہو گیا"),
         ("he-IL", "בחר/י קובץ", "gender", "בחירת קובץ"), ("he-IL", "האם אתה בטוח?", "gender", "למחוק?"), ("he-IL", "שְׁמִירַת הַקֹּבֶץ", "niqqud", "שמירת הקובץ"), ("he-IL", "חיבור לWi-Fi", "prefix", "חיבור ל־Wi-Fi"), ("he-IL", "נותרו 1 קבצים", "agreement", "נותר קובץ אחד"), ("he-IL", "נמחק על ידי המנהל", "translationese", "המנהל מחק"), ("he-IL", "הקובץ נשמר בהצלחה", "translationese", "הקובץ נשמר")]
# the packs of January 2027: a pair for each pattern, and right texts that come near to one
FOUND += [
    ('pt-BR', 'O ficheiro não foi encontrado.', 'words', 'O arquivo não foi encontrado.'),
    ('pt-BR', 'Vamos estar enviando um código para o seu e-mail.', 'gerund', 'Enviaremos um código para o seu e-mail.'),
    ('pt-BR', 'O aplicativo está a atualizar os dados.', 'gerund', 'O aplicativo está atualizando os dados.'),
    ('pt-BR', 'Disponível à partir de amanhã', 'crase', 'Disponível a partir de amanhã'),
    ('pt-BR', 'Use no mínimo 8 caractéres.', 'spelling', 'Use no mínimo 8 caracteres.'),
    ('pt-BR', 'Válido até 21 de Dezembro de 2026', 'capitals', 'Válido até 21 de dezembro de 2026'),
    ('pt-BR', 'Bem-vindo ao aplicativo', 'gender', 'Boas-vindas ao aplicativo'),
    ('pt-BR', 'Aplicar para uma vaga', 'falsefriends', 'Candidatar-se a uma vaga'),
    ('nl-NL', 'Controleer de internet verbinding.', 'compound', 'Controleer de internetverbinding.'),
    ('nl-NL', 'Vul je emailadres in.', 'email', 'Vul je e-mailadres in.'),
    ('nl-NL', '3 fotos geselecteerd', 'apostrophe', "3 foto's geselecteerd"),
    ('nl-NL', "Alle app's bijwerken", 'apostrophe', 'Alle apps bijwerken'),
    ('nl-NL', 'Ijsland', 'capitals', 'IJsland'),
    ('nl-NL', 'Geldig tot 21 December 2026', 'capitals', 'Geldig tot 21 december 2026'),
    ('nl-NL', 'Deze pagina is er ook in het engels.', 'capitals', 'Deze pagina is er ook in het Engels.'),
    ('nl-NL', 'De app is geupdate.', 'verbs', 'De app is geüpdatet.'),
    ('nl-NL', 'Wat vindt jij van deze app?', 'dt', 'Wat vind jij van deze app?'),
    ('nl-NL', 'Gebruik minimaal 8 karakters.', 'falsefriends', 'Gebruik minimaal 8 tekens.'),
    ('nl-NL', 'Deze combinatie maakt geen zin.', 'falsefriends', 'Deze combinatie is niet logisch.'),
    ('nl-NL', 'Het bestand is succesvol verwijderd.', 'translationese', 'Het bestand is verwijderd.'),
    ('ru-RU', 'Готово - можно закрыть окно', 'dash', 'Готово — можно закрыть окно'),
    ('ru-RU', 'Убедитесь что устройство включено.', 'comma', 'Убедитесь, что устройство включено.'),
    ('ru-RU', 'Пожалуйста введите пароль', 'comma', 'Введите пароль'),
    ('ru-RU', 'Удалено 21 файлов', 'agreement', 'Удалён 21 файл'),
    ('ru-RU', 'Выбрано: 5 файл(ов)', 'agreement', 'Выбрано файлов: 5'),
    ('ru-RU', '{name} добавил(а) фото', 'gender', 'Пользователь {name} добавил фото'),
    ('ru-RU', 'Доступно до 21 Декабря 2026 г.', 'capitals', 'Доступно до 21 декабря 2026 г.'),
    ('ru-RU', 'Сохранить Изменения', 'capitals', 'Сохранить изменения'),
    ('ru-RU', 'Файл был успешно сохранён.', 'translationese', 'Файл сохранён.'),
    ('ru-RU', 'Данное приложение не поддерживается.', 'translationese', 'Это приложение не поддерживается.'),
    ('pl-PL', 'Wybierz "Zapisz", aby kontynuować', 'quotes', 'Wybierz „Zapisz”, aby kontynuować'),
    ('pl-PL', 'Otwórz folder „Faktury“', 'quotes', 'Otwórz folder „Faktury”'),
    ('pl-PL', 'Pozostało 1 minut', 'number', 'Pozostała 1 minuta'),
    ('pl-PL', 'Usunięto 5 pliki', 'number', 'Usunięto 5 plików'),
    ('pl-PL', 'Usunąć 5 zdjęcia?', 'number', 'Usunąć 5 zdjęć?'),
    ('pl-PL', '12 pliki zostały usunięte', 'number', '12 plików zostało usuniętych'),
    ('pl-PL', 'Wybrano: 5 plik(ów)', 'number', 'Wybrane pliki: 5'),
    ('pl-PL', 'Jesteś już zalogowany', 'gender', 'To konto jest już zalogowane'),
    ('pl-PL', 'Zapomniałeś hasła?', 'gender', 'Nie pamiętasz hasła?'),
    ('pl-PL', 'Masz nie zapisane zmiany.', 'nie', 'Masz niezapisane zmiany.'),
    ('pl-PL', 'Upewnij się że urządzenie jest włączone.', 'comma', 'Upewnij się, że urządzenie jest włączone.'),
    ('pl-PL', 'Zmien haslo', 'letters', 'Zmień hasło'),
    ('pl-PL', 'Dostępne do 21 Grudnia 2026', 'capitals', 'Dostępne do 21 grudnia 2026'),
    ('pl-PL', 'Ustawienia Konta', 'capitals', 'Ustawienia konta'),
    ('pl-PL', 'Plik został pomyślnie zapisany.', 'translationese', 'Zapisano plik.'),
    ('pl-PL', 'To permanentnie usunie konto.', 'translationese', 'Konto zostanie trwale usunięte.'),
    ('tr-TR', 'Iptal', 'letters', 'İptal'),
    ('tr-TR', 'DEĞIŞTIR', 'letters', 'DEĞİŞTİR'),
    ('tr-TR', 'i̇ptal edildi', 'letters', 'iptal edildi'),
    ('tr-TR', '{name}’i silmek istiyor musunuz?', 'case', '{name} dosyasını silmek istiyor musunuz?'),
    ('tr-TR', "En çok {count}'e kadar seçin", 'case', 'En çok {count} dosya seçin'),
    ('tr-TR', '3 dosyalar silindi', 'number', '3 dosya silindi'),
    ('tr-TR', 'Pil 80% dolu', 'formats', 'Pil %80 dolu'),
    ('tr-TR', 'Toplam: 1.250,00 ₺', 'formats', 'Toplam: ₺1.250,00'),
    ('tr-TR', 'Sağlık Bakanlığı’na gönderildi', 'apostrophe', 'Sağlık Bakanlığına gönderildi'),
    ('tr-TR', 'Devam etmek istiyormusunuz?', 'apart', 'Devam etmek istiyor musunuz?'),
    ('tr-TR', 'Dosya silinsinmi?', 'apart', 'Dosya silinsin mi?'),
    ('tr-TR', 'Hoşgeldiniz', 'apart', 'Hoş geldiniz'),
    ('tr-TR', 'Dosya başarıyla yüklendi.', 'translationese', 'Dosya yüklendi.'),
    ('hi-IN', 'फ़ाइल सहेजी गई|', 'marks', 'फ़ाइल सहेजी गई।'),
    ('hi-IN', '100,000 डाउनलोड', 'formats', '1,00,000 डाउनलोड'),
    ('hi-IN', 'कुल ₹1,234,567', 'formats', 'कुल ₹12,34,567'),
    ('hi-IN', '3 में से २ फ़ाइलें', 'digits', '3 में से 2 फ़ाइलें'),
    ('hi-IN', 'आप के खाते में 2 डिवाइस हैं।', 'case', 'आपके खाते में 2 डिवाइस हैं।'),
    ('hi-IN', 'फ़िर से कोशिश करें', 'nukta', 'फिर से कोशिश करें'),
    ('hi-IN', '3 फाइल्स चुनी गईं', 'loan', '3 फ़ाइलें चुनी गईं'),
    ('hi-IN', 'फ़ाइल हटाओ', 'address', 'फ़ाइल हटाएँ'),
    ('hi-IN', 'क्या आप जारी रखना चाहते/चाहती हैं?', 'slash', 'जारी रखें?'),
    ('hi-IN', 'फ़ाइल सफलतापूर्वक अपलोड हो गई।', 'translationese', 'फ़ाइल अपलोड हो गई।'),
    ("ru-RU", "Нажмите \"Готово\" в окне", "quotes", "Нажмите «Готово» в окне"),
]
NEAR_RIGHT = [
    ('pt-BR', 'O arquivo está sendo enviado.'),
    ('pt-BR', 'Amanhã à tarde vamos estar viajando.'),
    ('pt-BR', 'Volte à página inicial e veja as opções a seguir.'),
    ('pt-BR', 'Entrega em Rio de Janeiro às 14h30'),
    ('pt-BR', 'Rua 25 de Março, 120'),
    ('pt-BR', 'Que ideia! Digite 8 caracteres.'),
    ('pt-BR', 'Aplicar para todas as contas'),
    ('pt-BR', 'Boas-vindas de volta!'),
    ('pt-BR', 'A equipe está a caminho.'),
    ('pt-BR', 'Use a senha enviada à sua conta.'),
    ('nl-NL', 'Wordt je account niet herkend? Log opnieuw in.'),
    ('nl-NL', 'Bestel in onze online winkel.'),
    ('nl-NL', 'De gedownloade bestanden staan in deze map.'),
    ('nl-NL', 'Een succesvol bedrijf begint met een goed plan.'),
    ('nl-NL', "Je foto's, video's en apps zijn bijgewerkt."),
    ('nl-NL', 'Stuur een e-mail naar email@example.com.'),
    ('nl-NL', 'In mei 2026 opende het café in de Engelse wijk.'),
    ('nl-NL', 'Kies de 3 karakters voor je verhaal.'),
    ('nl-NL', 'Account verwijderen? Instellingen blijven bewaard.'),
    ('nl-NL', 'De server is geüpgraded en de app is geüpdatet.'),
    ('nl-NL', 'Ben jij dit niet? Wijzig je wachtwoord.'),
    ('ru-RU', 'Удалено 11 файлов'),
    ('ru-RU', 'Осталось 111 минут'),
    ('ru-RU', 'Загружен 21 файл из 101'),
    ('ru-RU', 'Осталось 1,5 часа'),
    ('ru-RU', 'На странице 1 файлов нет.'),
    ('ru-RU', 'PDF-файл и Wi-Fi-сеть'),
    ('ru-RU', 'Пн. - пт. с 9:00 до 18:00'),
    ('ru-RU', 'Пароль — это ключ к аккаунту'),
    ('ru-RU', 'Проверьте, что устройство включено'),
    ('ru-RU', 'Пожалуйста, введите пароль'),
    ('ru-RU', 'Ваши данные сохранены'),
    ('ru-RU', 'Успешно создано 3 из 5 копий'),
    ('ru-RU', 'Успешно завершённые заказы'),
    ('ru-RU', 'Поздравляем с 8 Марта!'),
    ('ru-RU', 'Открыть Настройки'),
    ('ru-RU', 'Нажмите «Сохранить», чтобы продолжить'),
    ('ru-RU', 'Вы вышли из аккаунта'),
    ('ru-RU', 'Проверьте почту'),
    ('pl-PL', 'Usunięto 21 plików'),
    ('pl-PL', 'Usunięto 22 pliki'),
    ('pl-PL', 'Usunięto 112 plików'),
    ('pl-PL', 'W systemie Windows 10 pliki są w folderze „Pobrane”'),
    ('pl-PL', 'Pozostało 1,5 minuty'),
    ('pl-PL', '1\xa0001 plików'),
    ('pl-PL', 'Nie zapisano zmian'),
    ('pl-PL', 'Plik nie został zapisany'),
    ('pl-PL', 'Nie używaj tego hasła'),
    ('pl-PL', 'Zaloguj się, mimo że pracujesz w trybie offline'),
    ('pl-PL', 'Wybierz „Zapisz” albo „Anuluj”'),
    ('pl-PL', 'Ekran 27" i 32"'),
    ('pl-PL', 'Pomyślnie usunięto 3 z 5 plików'),
    ('pl-PL', 'Spotkanie przy ulicy 3 Maja 15'),
    ('pl-PL', 'Otwórz Ustawienia'),
    ('pl-PL', 'Masz 1 wiadomość'),
    ('pl-PL', 'Jesteś w trybie offline'),
    ('pl-PL', 'Masz niezapisane zmiany'),
    ('pl-PL', 'Czy na pewno usunąć konto?'),
    ('pl-PL', 'Otwórz katalog /haslo/ na serwerze'),
    ('pl-PL', 'Logowanie tylko z 1 urządzenia'),
    ('tr-TR', 'Işık kapalı'),
    ('tr-TR', 'Isı ayarı'),
    ('tr-TR', 'Ihlamur Sokağı'),
    ('tr-TR', 'IŞIKLARI KAPAT'),
    ('tr-TR', 'Indirect'),
    ('tr-TR', '<b>Ayarlar</b>’a gidin'),
    ('tr-TR', 'İzmir’de 3 dosya paylaşıldı'),
    ('tr-TR', 'Android 14 cihazlar destekleniyor'),
    ('tr-TR', '2026 siparişleri'),
    ('tr-TR', '2026 siparişler listesi'),
    ('tr-TR', '1990’lar'),
    ('tr-TR', 'Son 7 gün'),
    ('tr-TR', 'Saatler ve dakikalar'),
    ('tr-TR', '%80’i tamamlandı'),
    ('tr-TR', '%{count} tamamlandı'),
    ('tr-TR', '₺1.250,00'),
    ('tr-TR', '1.250,00 TL'),
    ('tr-TR', 'Hızı 2 %50 artır'),
    ('tr-TR', 'Ahmet Bey’e gönderildi'),
    ('tr-TR', 'Chrome’u aç'),
    ('tr-TR', 'Hazır mısınız?'),
    ('tr-TR', 'Emin misiniz?'),
    ('tr-TR', 'Siz hazırsınız'),
    ('tr-TR', 'Sınavı başarıyla geçtiniz'),
    ('tr-TR', 'Silinsin mi?'),
    ('tr-TR', 'Her şey hazır'),
    ('tr-TR', '{name} kullanıcısına gönder'),
    ('tr-TR', "'{name}' silinsin mi?"),
    ('tr-TR', 'Bildirimler kapatılsın mı?'),
    ('hi-IN', 'होम | सेटिंग'),
    ('hi-IN', '1,00,000 डाउनलोड'),
    ('hi-IN', '10,00,000 लोग'),
    ('hi-IN', '12,34,567.5'),
    ('hi-IN', '12,345 संदेश'),
    ('hi-IN', '3 करोड़ लोग'),
    ('hi-IN', 'आपको 3 संदेश मिले।'),
    ('hi-IN', 'आप ही के लिए'),
    ('hi-IN', 'इस कीबोर्ड को बंद करें'),
    ('hi-IN', 'फ़िरोज़ ने संदेश भेजा'),
    ('hi-IN', 'सफल रहा'),
    ('hi-IN', 'फल और सब्ज़ी'),
    ('hi-IN', '<b>फ़ाइल</b> हटाई गई।'),
    ('hi-IN', 'PIN डालें'),
    ('hi-IN', 'Wi-Fi बंद है'),
    ('hi-IN', 'चालू/बंद'),
    ('hi-IN', 'सहायता/भर्ती'),
    ('hi-IN', '3 फ़ोटो हटाएँ?'),
    ('hi-IN', '3 संदेश हटाए गए'),
    ('hi-IN', 'आप 2 डिवाइस जोड़ सकते हैं।'),
    ("ru-RU", "Экран 27\" и 32\""), ("ru-RU", "Папка «Отчёты „Весна“ и „Лето“»"),
]
FOUND = [x for x in FOUND if not x[2].endswith("0")]
for loc, wrong, topic, right in FOUND:
    case("%s %s: found, and quiet when it is said well" % (loc, topic), topic in topics(wrong, loc) and not topics(right, loc), (topics(wrong, loc), topics(right, loc)))

# ---- names and codes are no fault
for loc, text in (("ja-JP", "ToolBox 2.0を開く"), ("zh-CN", "通过 Bluetooth 连接"), ("vi-VN", "Phiên bản 2.0: %1$s"), ("fr-FR", "Ouvrir https://example.org"), ("de-DE", "Öffne %s"), ("th-TH", "ก่อน 18:00 น."), ("es-ES", "Enero"), ("ar-SA", "إعدادات Bluetooth"), ("en-GB", "Colour"), ("ko-KR", "을지로 3가"), ("ar-SA", "يعمل مع Bluetooth 5 منذ ٣ أيام"), ("ar-SA", "من قبل"), ("fa-IR", "Bluetooth 5 با ۳ دستگاه"), ("fa-IR", "میان دو میز"), ("he-IL", "צה״ל 24/7"), ("he-IL", "בית־ספר"), ("he-IL", "בהצלחה!"), ("ur-PK", "بھائی کے ساتھ USB 3.0"),
                  ("ko-KR", "실수 없이 진행하세요"), ("ko-KR", "점수 없음"), ("es-MX", "Batería: 80%"), ("de-DE", "5%-Klausel"), ("de-DE", "support@email.example.com"), ("en-US", "Version 1 files a report"), ("en-US", "3-day pass, 2 user accounts"), ("en-US", "10:01 messages"), ("vi-VN", "Tầng 3 còn các phòng"), ("id-ID", "Buka di perangkat ini"), ("zh-HK", "軟件更新"), ("it-IT", "File e cookie"), ("ja-JP", "時間を選んでください"), ("en", "{count, plural, one {# file} other {# files}}")):
    case("%s: a right text with a name, code or usual form stays quiet" % loc, not topics(text, loc), topics(text, loc))

for loc, text in NEAR_RIGHT:
    case("%s: a right text that comes near to a pattern stays quiet: %s" % (loc, text), not topics(text, loc), topics(text, loc))

# ---- layers
case("a language, its script and its region are kept apart", ll.parts("zh-HK") == ("zh", "Hant", "HK") and ll.parts("zh-Hans-HK") == ("zh", "Hans", "HK") and ll.parts("es-419") == ("es", "", "419") and ll.parts("sr-Latn-RS") == ("sr", "Latn", "RS"))
h, _, state = ll.resolve("zh-TW")
case("a narrower layer wins, the wider ones stay", h["script"]["layer"] == "zh-Hant" and h["marks"]["layer"] == "zh" and h["form"]["layer"] == "all languages" and state == "GUIDED")
h, _, state = ll.resolve("ar-MA")
case("script and language both speak", h["direction"]["layer"] == "script:Arab" and h["agreement"]["layer"] == "ar")
h, _, state = ll.resolve("sw-KE")
case("a language nobody described is no obstacle, and is named so", state == "GENERIC" and h and not topics("Hifadhi mabadiliko", "sw-KE"))
pb.template("project", TMP / "P.xlsx", False)
rows = [dict(Locale="de-DE", Rule="address", Value="Sie", Status="APPROVED", Scope="brand", Locked="yes"), dict(Locale="de-DE", Rule="address", Value="du", Status="APPROVED", Scope="project", Locked=""),
        dict(Locale="de-DE", Rule="command", Value="Verb am Ende", Status="DRAFT", Scope="project", Locked=""), dict(Locale="sw-KE", Rule="address", Value="wewe", Status="APPROVED", Scope="project", Locked=""), dict(Locale="fr-FR", Rule="address", Value="tu", Status="APPROVED", Scope="project", Locked="")]
ll.put(TMP / "locales.csv", rows, ["Locale", "Rule", "Value", "Status", "Scope", "Locked"])
h, notes, state = ll.resolve("de-DE", str(TMP / "locales.csv"))
case("what the brand locked is not overridden by the project, and that is said", h["address"]["text"] == "Sie" and any("locked" in x for x in notes), (h["address"], notes))
case("the project overrides the general advice, a draft of it does not bind", h["command"]["text"] == "Verb am Ende" and h["command"]["level"] == "ADVICE" and h["command"]["over"], h["command"])
h, _, state = ll.resolve("sw-KE", str(TMP / "locales.csv"))
case("a new language needs rows in the project's file, no code", state == "PROJECT" and h["address"]["text"] == "wewe" and h["address"]["level"] == "RULE")
case("rules of one language do not reach another", ll.resolve("de-DE", str(TMP / "locales.csv"))[0]["address"]["text"] != "tu")
case("the guidance for a translator marks what is only advice", any(x.startswith("address: Sie") and "(advice)" not in x for x in ll.lines("de-DE", str(TMP / "locales.csv"))) and any("(advice)" in x for x in ll.lines("de-DE")))

# ---- across the texts
d = ll.drift([dict(Key="a", Locale="de-DE", Target="Speichere deine Datei"), dict(Key="b", Locale="de-DE", Target="Bitte prüfen Sie die Datei"), dict(Key="c", Locale="de-DE", Target="Sie sind offline")])
case("two forms of address in one language are found, the beginning of a sentence decides nothing", d and set(d[0][1]) == {"du", "Sie"} and d[0][1]["Sie"] == ["b"], d)
case("one form is no drift", not ll.drift([dict(Key="a", Locale="fr-FR", Target="Votre compte"), dict(Key="b", Locale="fr-FR", Target="Vous avez un message")]))
case("two speech levels in Korean", len(ll.drift([dict(Key="a", Locale="ko-KR", Target="저장했습니다."), dict(Key="b", Locale="ko-KR", Target="다시 시도하세요.")])) == 1)
case("two spellings of English, words that only look so do not count", len(ll.drift([dict(Key="a", Locale="en-US", Target="Customize color"), dict(Key="b", Locale="en-US", Target="Organise files")])) == 1 and not ll.drift([dict(Key="a", Locale="en-US", Target="Customize"), dict(Key="b", Locale="en-US", Target="Otherwise, advise")]))

for loc, one, two in (("fa", "حساب شما", "حساب تو"), ("ur", "آپ کی فائل", "تمہارا اکاؤنٹ"), ("he", "החשבון שלך", "הקבצים שלכם"), ("nl", "Je bestand", "Uw account"), ("ru", "Ваш файл", "Твой профиль"), ("hi", "आप लॉग इन हैं", "तुम लॉग इन हो"), ("fi", "Sinun tiedostosi", "Teidän tilinne"), ("it", "Il tuo file", "Il file e il Suo account"), ("sl", "Vaša datoteka", "Tvoj račun"), ("hr", "Vaša datoteka", "Tvoj račun"), ("uz", "Sizning faylingiz", "Sening hisobing")):
    case("%s: two forms of address" % loc, len(ll.drift([dict(Key="a", Locale=loc, Target=one), dict(Key="b", Locale=loc, Target=two)])) == 1)
WANTED = "en_English (Final) | vi_Vietnamese | ar_Arabic | nl_Dutch | fr_FR (French) | fr_CA (French Canada) | de_German | ru_Russian | es_Spanish | hi_Hindi | id_Indonesian | th_Thai | pt_Portuguese | fi_Finnish | it_Italian | sl_Slovenian | uz_Uzbek | hr_Croatian"
tags = ll.pb_locales(WANTED)
case("languages as people write them in a heading", tags == "en vi ar nl fr-FR fr-CA de ru es hi id th pt fi it sl uz hr".split(), tags)
case("each of them is described, none only in general", all(ll.resolve(x)[2] == "GUIDED" for x in tags), [x for x in tags if ll.resolve(x)[2] != "GUIDED"])
import qa_check as qa
case("each has its decimal sign and plural branches", all((x.split("-")[0] in qa.DECIMAL_COMMA) != (x.split("-")[0] in qa.DECIMAL_POINT) and x.split("-")[0] in qa.CARDINAL for x in tags))
try:
    ll.pb_locales("de, Klingonisch")
    case("a language nobody knows stops, it is not left out", False)
except ValueError as err:
    case("a language nobody knows stops, it is not left out", "Klingonisch" in str(err))

# ---- the table for the project
ll.put(TMP / "t.csv", [dict(Key="a", Locale="ja-JP", Target="ﾌｧｲﾙ"), dict(Key="b", Locale="ja-JP", Target="あなたの設定")], ["Key", "Locale", "Target"])
with contextlib.redirect_stdout(quiet["run"]):
    code = ll.main(["look", str(TMP / "t.csv"), "--out", str(TMP / "look.csv")])
    ll.main(["add", "ko-KR", "sw-KE", "--out", str(TMP / "new.csv")])
r = ll.rows_of(TMP / "look.csv")
case("a rule counts, advice does not", code == 1 and {(x["Key"], x["Level"]) for x in r} == {("a", "RULE"), ("b", "ADVICE")}, r)
r = ll.rows_of(TMP / "new.csv")
case("a new language comes as a table to edit, all of it proposed, each line with its basis", {x["Locale"] for x in r} == {"ko-KR", "sw-KE"} and {x["Status"] for x in r} <= {"PROPOSED", "VERIFIED", "PROVISIONAL", "DRAFT", ""} and not any(x["Status"] == "APPROVED" for x in r), {x["Status"] for x in r})
before, after = ll.resolve("ko-KR")[0], ll.resolve("ko-KR", str(TMP / "new.csv"))[0]
case("proposed lines change nothing", all(after[k] == v for k, v in before.items()))
r = [dict(x, Status="APPROVED", Value="해요 style") if x["Locale"] == "ko-KR" and x["Rule"] == "speech" else x for x in r]
ll.put(TMP / "new2.csv", r, ["Locale", "Rule", "Value", "Status", "Evidence", "Note"])
h, _, state = ll.resolve("ko-KR", str(TMP / "new2.csv"))
case("a line somebody approved in that table binds", state == "PROJECT" and h["speech"]["text"] == "해요 style" and h["speech"]["level"] == "RULE", h["speech"])
data = ll.store()
case("every line of the store has level and basis, and no speaker is claimed", all(x["level"] in ("RULE", "ADVICE") and x["basis"] in ("STANDARD", "GUIDE", "ASSISTANT") for v in data["layers"].values() for x in v) and data["checked_by_people"] == [])
case("advice of an assistant never binds", not [x for v in data["layers"].values() for x in v if x["basis"] == "ASSISTANT" and x["level"] == "RULE"])

# ---- the packs: each known to the project tool, with its marks, its table and its questions
import l10n_project as lp
packs = {p.stem: p.read_text(encoding="utf-8") for p in (pathlib.Path(__file__).resolve().parent.parent / "refs/locales").glob("*.md") if p.stem != "_template"}
case("the project tool knows exactly the packs that ship", set(packs) == set(lp.PACKS), set(packs) ^ set(lp.PACKS))
case("an Arab country without a pack of its own is led to the one that names its differences", all(lp.maturity({"locales": []}, x)["guidance"].startswith("pack ar-SA") and x[3:] in packs["ar-SA"] for x in lp.NEAR if x != "ar") and lp.maturity({"locales": []}, "ar-IQ")["guidance"] == "none")
KINDS = ("Button", "State", "Error", "Warning", "Form help", "Question", "Notification")
for loc, text in sorted(packs.items()):
    if loc.startswith("fr-"):
        continue
    kinds = {row.split("|")[1].strip() for row in text.split("\n") if row.startswith("| ")}
    case("%s: a row for each kind of text, the marks, nobody claimed" % loc, all(k in kinds for k in KINDS if (loc, k) != ("en-GB", "Question")) and "[J]" in text and "[C]" in text and "Confirmed by a person: none" in text and "## Ask a native speaker" in text, [k for k in KINDS if k not in kinds])
    for row in text.split("\n"):
        cells = [c.strip() for c in row.split("|")]
        if len(cells) == 7 and cells[1] in KINDS + ("Progress", "Form field"):
            hard = [x for x in ll.look(cells[3], loc) if x[0] == "RULE"]
            case("%s %s: the good example breaks no rule the script knows" % (loc, cells[1]), not hard, (cells[3], hard))

# ---- signs of a translated text: a table of before and after in each pack, and the better text carries no sign itself
for loc, text in sorted(packs.items()):
    part = text.split("## Signs of a translated text")[1].split("\n## ")[0]
    rows = [[c.strip() for c in r.split("|")[1:-1]] for r in part.split("\n") if r.startswith("| ")][1:]
    case("%s: signs with before and after" % loc, len(rows) >= (4 if loc in ("fr-CA", "en-GB") else 6) and all(len(r) == 3 and all(r) and r[1] != r[2] for r in rows), rows)
    case("%s: the better text shows none of the signs the script knows" % loc, not [r[2] for r in rows if ll.look(r[2], loc)], [(r[2], ll.look(r[2], loc)) for r in rows if ll.look(r[2], loc)])
    case("%s: the script sees at least one of the signs" % loc, any(ll.look(r[1], loc) for r in rows))
case("each described language has a line on signs, and an example where no pack ships", all(any(x["topic"] == "translationese" and (k in {p.split("-")[0] for p in packs} or "Before: " in x["text"] and "After: " in x["text"]) for x in v) for k, v in data["layers"].items() if len(k) == 2), [k for k in data["layers"] if len(k) == 2])

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
