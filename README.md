# Pip-Boy 3000 Mk IV

Наручный Pip-Boy с локальным интерфейсом, физическими ручками и корпусом для FDM-печати. Первая сборка ориентирована на Raspberry Pi 4 Model B. Интерфейс и основные функции прототипа должны работать без Wi-Fi.

| Раздел | Содержимое |
| --- | --- |
| [Софт](software/README.md) | Интерфейс Python/Pygame, графика, звуки и инструкция запуска |
| [Электроника](hardware/README.md) | Комплектующие для стенда, варианты экрана и замеры перед сборкой |
| [CAD](cad/zapwizard_unfinished/) | Архив ZapWizard с деталями и полной сборкой в STEP |
| [Примерка Pi 4 B](cad/pi4-fit/README.md) | Компоновка платы за экраном и макет для FDM-печати |
| [Печать](print/README.md) | 61 STL, манифест и скрипт проверки комплекта |
| [Заметки](docs/PROJECT_NOTES.md) | История проекта ZapWizard и материалы для справки |

## Первая сборка

1. Примерить [макет Raspberry Pi 4 B](cad/pi4-fit/README.md) в передней половине. Проверить закрытие корпуса и прокладку кабелей USB-C и micro-HDMI.
2. По реальным габаритам платы, кабелей и выбранного экрана сделать держатель платы и пробную рамку. Проверить посадку деталей после печати.
3. После проверки корпуса запустить интерфейс на Raspberry Pi с имеющимся монитором и USB-клавиатурой. Затем проверить физическое управление и работу без сети.
4. Измерить потребление стенда от внешнего питания и подобрать аккумулятор.

Проверка файлов печати из корня репозитория:

```sh
python print/verify_stl.py
```

## Исходные материалы

- Софт перенесён из [форка pypboy](https://github.com/Zarrock1/pypboy/commit/2679fc6f53e7ea137008f1a543c93c563e3a857e). [Лицензия кода](software/LICENSE).
- CAD и STL — *Pip-Boy Unfinished Version* Джошуа Дриггса (ZapWizard), CC BY-NC-SA 4.0. [Архив автора](https://drive.google.com/drive/folders/1NlcHtdtjH62fnaz1pvxRJu8AqO-tezmg) · [Условия лицензии](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- Архив рендера KeyShot в [папке Render](cad/zapwizard_unfinished/Render/) разделён на две части. Запустите в этой папке `cat "Keyshot Render, Pip-Boy.zip.part"* > "Keyshot Render, Pip-Boy.zip"` в Bash или `copy /b "Keyshot Render, Pip-Boy.zip.part00"+"Keyshot Render, Pip-Boy.zip.part01" "Keyshot Render, Pip-Boy.zip"` в Windows CMD.
