# rogdeck

Convierte un celular Android viejo en un panel de monitoreo para tu PC con Linux, por cable USB.

- Temperatura y uso de CPU y GPU, RAM y ventiladores
- Perfiles de energía y controles de música
- Chuleta rotativa de comandos y atajos
- Colores de tu tema de Omarchy
- App nativa mínima: se abre sola al conectar y mantiene la pantalla encendida

## Requisitos
Arch u Omarchy, Android 7 o superior con depuración USB. Probado con Huawei P10 lite y ASUS ROG Strix G16.
Los sensores están pensados para CPU Intel, GPU NVIDIA y portátiles ASUS.

## Instalación

    ./install.sh

Sin instalar por cable: descarga `rogdeck.apk` de Releases en el celular, instálalo, activa la depuración USB y conéctalo. El PC detecta la app y la abre.

Los botones eco/med/max requieren un G-Helper que acepte `ghelper --mode` (beta-754 o posterior).

## Seguridad
- El servidor solo escucha en `127.0.0.1` y llega al celular por el cable (`adb reverse`).
- Cada petición de datos o control exige una clave aleatoria que solo recibe la app.
- Las acciones son una lista cerrada; no se ejecuta texto del celular.
- La depuración USB da control amplio del teléfono al PC que autorices. Actívala solo en equipos de confianza.

## Desinstalar

    systemctl --user disable --now rogdeck rogdeck-usb
    adb uninstall io.github.terminator2424.rogdeck

## Licencia
MIT. La tipografía Chakra Petch usa la licencia OFL (`web/fonts/OFL.txt`).
