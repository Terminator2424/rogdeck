<p align="center"><img src="docs/social.png" alt="rogdeck: un Android viejo como panel de monitoreo para Linux"></p>

<p align="center">
<a href="../../actions"><img src="../../actions/workflows/ci.yml/badge.svg" alt="ci"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-4f8a88" alt="MIT"></a>
<a href="../../releases/latest"><b>Descargar APK</b></a>
</p>

Tu celular viejo, en el escritorio, mostrando cómo va el PC. Conectado por USB, sin usar la red.

## Vistas

| Atajos de Omarchy | Música y volumen |
|---|---|
| ![Panel con atajos](docs/atajos.png) | ![Panel con música](docs/musica.png) |

<sub>Capturas de la interfaz con datos de ejemplo.</sub>

## Qué hace

- Temperatura y uso de CPU y GPU, RAM y ventiladores
- Modos eco, med y max enlazados con G-Helper
- Controles de música y volumen
- Atajos de Omarchy en cinco páginas
- App nativa mínima que se abre al conectar el cable

## Requisitos

- Arch u Omarchy
- Android 7 o superior con depuración USB
- Para los modos: un G-Helper que acepte `ghelper --mode` (beta-754 o posterior)

Probado en un ASUS ROG Strix G16 con un Huawei P10 lite. Los sensores están pensados para CPU Intel, GPU NVIDIA y portátiles ASUS.

## Instalación

    git clone https://github.com/Terminator2424/rogdeck
    cd rogdeck
    curl -LO https://github.com/Terminator2424/rogdeck/releases/latest/download/rogdeck.apk
    ./install.sh

Si tu celular no permite instalar por cable, descarga el APK desde el propio celular, instálalo, activa la depuración USB y conéctalo.

## Cómo funciona

Un servidor en Python escucha solo en `127.0.0.1`. `adb reverse` lo lleva al celular por el cable. El PC revisa cada 3 segundos y abre el panel solo en los celulares que tengan la app.

## Seguridad

- Cada petición exige una clave aleatoria que solo recibe la app.
- Las acciones son una lista cerrada: no se ejecuta texto enviado por el celular.
- La depuración USB da control amplio del teléfono: actívala solo con equipos de confianza.

## Desinstalar

    systemctl --user disable --now rogdeck rogdeck-usb
    adb uninstall io.github.terminator2424.rogdeck

## Licencia

MIT. La tipografía Chakra Petch usa la licencia OFL (`web/fonts/OFL.txt`).
