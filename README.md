# Pip-Boy 3000 Mk IV

Наручный Pip-Boy с локальным интерфейсом, физическими ручками и корпусом для FDM-печати. Первая сборка ориентирована на Raspberry Pi 4 Model B. Интерфейс и основные функции прототипа должны работать без Wi-Fi.

| Раздел | Содержимое |
| --- | --- |
| [Софт](software/README.md) | Интерфейс Python/Pygame, графика, звуки и инструкция запуска |
| [Электроника](hardware/README.md) | Комплектующие для стенда, варианты экрана и замеры перед сборкой |
| [CAD](cad/zapwizard_unfinished/) | Архив ZapWizard с деталями и полной сборкой в STEP |
| [Примерка Pi 4 B](cad/pi4-fit/README.md) | Съёмная рамка, сборка STEP, макет платы и порядок установки |
| [Дисплей SPI 2,8″](cad/spi28/README.md) | Рамка TZT ST7789V, четыре прижима и макет модуля |
| [Крышка без винтов и управление](cad/power/SLIDE.md) | Скрытый A1653, две ручки с нажатием, вентиляция и комплект для примерки |
| [Крышка на винтах](cad/power/CASSETTE.md) | Отсек A1653 вместо голокассеты, штатная задняя часть и прежние ручки |
| [Наружное питание](cad/power/README.md) | Альтернативная сборка с доступом к A1653 на двух ремешках |
| [Печать](print/README.md) | 61 STL, манифест и скрипт проверки комплекта |
| [Заметки](docs/PROJECT_NOTES.md) | История проекта ZapWizard и материалы для справки |

## Первая сборка

![Сдвижная крышка и две ручки с нажатием](cad/power/slide.png)

1. Начать с [примерочного комплекта 3MF](cad/power/slide-trial.3mf) и [рамки Pi 4 B](cad/pi4-fit/pi4b-carrier.stl). До печати половин проверить защёлку, ручки и [посадку аккумулятора с кабелем](cad/power/CASSETTE.md#как-уложить-кабель).
2. Для [версии с защёлкой](cad/power/SLIDE.md) взять переднюю половину `front-slide.stl`, крышку `slide-lid.stl` и исходную заднюю половину. [Примерить Pi](cad/pi4-fit/README.md) на четырёх стойках, проверить зазоры у Ethernet, радиатора и доступ к USB-C.
3. Примерить [рамку SPI-дисплея TZT 2,8″](cad/spi28/README.md), сверить глубину по реальному модулю, проверить жгут и закрывание корпуса без питания.
4. Проверить питание и нагрев на столе. Для отладки интерфейса использовать внешний монитор 10″ по HDMI с отдельным питанием и USB-клавиатуру. Измерить потребление Pi с подсветкой и органами управления, проверить время работы от аккумулятора.

Проверка файлов печати из корня репозитория:

```sh
python print/verify_stl.py
```

## Исходные материалы

- Софт перенесён из [форка pypboy](https://github.com/Zarrock1/pypboy/commit/2679fc6f53e7ea137008f1a543c93c563e3a857e). [Лицензия кода](software/LICENSE).
- CAD и STL — *Pip-Boy Unfinished Version* Джошуа Дриггса (ZapWizard), CC BY-NC-SA 4.0. [Архив автора](https://drive.google.com/drive/folders/1NlcHtdtjH62fnaz1pvxRJu8AqO-tezmg) · [Условия лицензии](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- Архив рендера KeyShot в [папке Render](cad/zapwizard_unfinished/Render/) разделён на две части. Запустите в этой папке `cat "Keyshot Render, Pip-Boy.zip.part"* > "Keyshot Render, Pip-Boy.zip"` в Bash или `copy /b "Keyshot Render, Pip-Boy.zip.part00"+"Keyshot Render, Pip-Boy.zip.part01" "Keyshot Render, Pip-Boy.zip"` в Windows CMD.
