# Pip-Boy 3000 Mk IV

Наручный Pip-Boy с локальным интерфейсом, физическими ручками и корпусом для FDM-печати. Первая сборка ориентирована на Raspberry Pi 4 Model B. Интерфейс и основные функции прототипа должны работать без Wi-Fi.

| Раздел | Содержимое |
| --- | --- |
| [Софт](software/README.md) | Интерфейс Python/Pygame, графика, звуки и инструкция запуска |
| [Электроника](hardware/README.md) | Комплектующие для стенда, варианты экрана и замеры перед сборкой |
| [CAD](cad/zapwizard_unfinished/) | Архив ZapWizard с деталями и полной сборкой в STEP |
| [Печать](print/README.md) | 61 STL, манифест и скрипт проверки комплекта |
| [Заметки](docs/PROJECT_NOTES.md) | История проекта ZapWizard и материалы для справки |

## Первая сборка

1. Запустить интерфейс на Raspberry Pi с обычным монитором и USB-клавиатурой. Для автономного режима потребуется доработка карт и проверка запуска без сети.
2. Подключить RP2040 по USB и проверить переключение разделов и прокрутку энкодером.
3. Проверить выбранный дисплей на стенде. По его габаритам и месту под кабели сделать пробную рамку и крепление платы.
4. Проверить посадку корпуса и измерить потребление от внешнего питания. Подобрать аккумулятор по результатам замеров.

Проверка файлов печати из корня репозитория:

```sh
python print/verify_stl.py
```

## Исходные материалы

- Софт перенесён из [форка pypboy](https://github.com/Zarrock1/pypboy/commit/2679fc6f53e7ea137008f1a543c93c563e3a857e). [Лицензия кода](software/LICENSE).
- CAD и STL — *Pip-Boy Unfinished Version* Джошуа Дриггса (ZapWizard), CC BY-NC-SA 4.0. [Архив автора](https://drive.google.com/drive/folders/1NlcHtdtjH62fnaz1pvxRJu8AqO-tezmg) · [Условия лицензии](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- Архив рендера KeyShot в [папке Render](cad/zapwizard_unfinished/Render/) разделён на две части. Запустите в этой папке `cat "Keyshot Render, Pip-Boy.zip.part"* > "Keyshot Render, Pip-Boy.zip"` в Bash или `copy /b "Keyshot Render, Pip-Boy.zip.part00"+"Keyshot Render, Pip-Boy.zip.part01" "Keyshot Render, Pip-Boy.zip"` в Windows CMD.
