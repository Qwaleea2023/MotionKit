[English](./README.md) · [Русский](./README.ru.md) · **Español** · [简体中文](./README.zh-CN.md) · [Português (Brasil)](./README.pt-BR.md) · [Deutsch](./README.de.md)

![MotionKit — Captura de movimiento a partir de vídeo](./motionkit-cover.jpg)

# MotionKit 0.1.0

Convierte un vídeo corto de una sola persona en una animación 3D en tu PC. Elige un fragmento y un modo de contacto. Obtendrás archivos FBX y BVH, las coordenadas de las articulaciones y un vídeo sincronizado para revisar el movimiento.

**Windows x64 · GPU NVIDIA · RGB MoCap + GEM-X · 30 fps**

MotionKit organiza el procesamiento, aplica los ajustes elegidos, inicia la exportación y comprueba la duración. También muestra dos vistas del esqueleto junto al vídeo original. [RGB MoCap de toyxyz](https://github.com/toyxyz/toyxyz_RGBMocap) y GEM-X se encargan de estimar las poses, corregir los contactos y exportar la animación del esqueleto.

El procesamiento se realiza en tu equipo. RGB MoCap y los archivos de los modelos se instalan por separado. El repositorio no incluye grabaciones, pesos de los modelos ni animaciones terminadas.

## Inicio rápido

Si ya tienes RGB MoCap y GEM-X configurados, ve al paso 3. La interfaz está en ruso. Junto a cada etiqueta encontrarás su significado en español. También puedes [usar PowerShell](#ejecutar-desde-powershell).

1. Instala la versión de RGB MoCap para Windows en una carpeta con una ruta corta y permisos de escritura. Ejecuta `install.cmd`. Cierra RGB MoCap antes de ejecutar `Setup_GEMX.cmd`. Consulta las condiciones de uso de cada componente externo.
2. Abre `RGBMoCap.cmd` y selecciona **GEM-X → Model Manager → Download All**. Cuando terminen las descargas, ejecuta **Help → Check System**. Necesitas conexión a Internet para instalar el programa y descargar los modelos. Consulta la [guía de GEM-X](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/GEMX.md).
3. Coloca la carpeta `MotionKit` junto a `RGBMoCap` o `toyxyz_RGBMocap`. Ejecuta `Start.cmd`. Si te pide una ubicación, selecciona el archivo `RGBMoCap.cmd` de tu instalación. También puedes asignar a `RGBMOCAP_HOME` la ruta de la carpeta que lo contiene. MotionKit utiliza el intérprete de Python incluido en RGB MoCap.
4. Pulsa **Проверить установку** (Comprobar instalación). Elige el archivo en **Видео** (Vídeo) y la carpeta de destino en **Куда сохранить** (Guardar en). Indica **Начало, с** (Inicio) y **Конец, с** (Fin) en segundos. Deja el final en blanco para procesar hasta el último fotograma. Para la primera prueba, usa una toma de 2 a 5 segundos sin cortes, con la cámara fija y las manos y los pies a la vista.
5. Elige un modo en **Движение** (Movimiento) y un esqueleto en **Экспорт** (Exportación). Marca **Добавить меш манекена в FBX** para incluir la malla del maniquí. Pulsa **Обработать видео** (Procesar vídeo) y después **Открыть результат** (Abrir resultados). Revisa `export/review.mp4` antes de importar el FBX en tu editor.

## Modos de contacto

| Modo | Interfaz | Valor de `--preset` | Suavizado | Contactos |
| --- | --- | --- | --- | --- |
| Marcha | Ходьба | `ground` | Normal | Ambos pies en un mismo plano |
| Parkour | Паркур | `parkour` | Suave | Pies y palmas a distintas alturas |
| Rodadas | Перекаты | `floorwork` | Suave | Pies, palmas y cuerpo en un mismo plano |
| Sin corrección | Без коррекции | `raw` | Desactivado | Movimiento original de GEM-X |

Cada ejecución procesa una toma continua de 4 a 1800 fotogramas, hasta 60 segundos. Si la grabación es más larga, delimita un fragmento. Separa las tomas donde haya cortes de montaje.

Si detectas deslizamientos, giros rápidos o extremidades ocultas, compara la toma corregida con la captura original. Las posiciones de contacto son estimaciones. El animador debe ajustar el movimiento a la geometría de los obstáculos, reconstruir las poses ocultas y afinar las acrobacias complejas.

## Archivos de salida

Cada ejecución crea una carpeta `take_…` y conserva las tomas anteriores.

| Archivo | Contenido |
| --- | --- |
| `export/soma.fbx`, `export/soma.bvh` | Animación del esqueleto SOMA. El BVH es compatible con el perfil Generic / Blender. El FBX puede incluir huesos auxiliares. |
| `export/manny.fbx` o `export/quinn.fbx` | Animación del maniquí de UE5 elegido, con malla opcional. Para UEFN hay que adaptar la animación al esqueleto de destino por separado. |
| `export/review.mp4` | Vídeo sin sonido con las vistas XY y ZY de la pose SOMA antes de transferirla al maniquí. Ambas vistas centran la pelvis en el eje horizontal. El turquesa indica el lado izquierdo del intérprete y el naranja, el derecho. |
| `export/joints.csv` | Número de fotograma desde cero, tiempo en segundos y coordenadas globales de 77 articulaciones SOMA en centímetros, con el eje Y hacia arriba. Las posiciones se registran antes de trasladar el esqueleto al origen durante la exportación. |
| `export/solver.json` | Informe del cálculo de contactos cuando la corrección está activa. |
| `report.json` | Parámetros de la toma, número de fotogramas, tamaños de archivo y sumas de comprobación SHA-256. |
| `capture/`, `process.log` | Proyecto local de RGB MoCap y registro de diagnóstico. Consérvalos para futuras ediciones. |

**No subas las carpetas de las tomas al repositorio.** Contienen fotogramas originales y rutas locales.

Para ajustar los contactos, abre `capture/project.json` en RGB MoCap. Revisa los intervalos de contacto de las manos y los pies, aplica la corrección y vuelve a exportar desde RGB MoCap. Para editar en Cascadeur, exporta el maniquí con su malla y crea el rig de control por separado.

## Ejecutar desde PowerShell

Ejecuta estos comandos desde la carpeta MotionKit con RGB MoCap instalado en la carpeta contigua `RGBMoCap`. El ejemplo comprueba la instalación y procesa el intervalo del segundo 1 al 4 de `clip.mp4` con el modo de parkour y el esqueleto de Manny.

```powershell
$env:RGBMOCAP_HOME = (Resolve-Path '..\RGBMoCap').Path
$python = Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'
& $python -I -B -X utf8 .\motionkit.py --check
& $python -I -B -X utf8 .\motionkit.py .\clip.mp4 --start 1 --end 4 --preset parkour --target manny --out .\output
```

| Opción | Valores o función |
| --- | --- |
| `--preset` | `ground`, `parkour`, `floorwork` o `raw` |
| `--target` | `soma`, `manny` o `quinn` |
| `--mesh` | Incluye la malla del maniquí |
| `--rgb` | Indica la ruta de instalación de RGB MoCap |

El código de salida 0 indica que el proceso terminó correctamente. Si falla, consulta `process.log` en la carpeta de la toma. Si el programa no se abre, comprueba que la instalación de Windows incluya `runtime/python.exe` y `cli_boot.py`.

## Espacio y compatibilidad

En un equipo de prueba con Windows y una RTX 3080, RGB MoCap y el modelo GEM-X ocupaban unos 23,6 GB. Se contaron una sola vez los archivos con enlaces físicos y se excluyeron la caché de descargas y los vídeos. Reserva entre 45 y 50 GB de espacio libre para una instalación nueva. El consumo real depende de las versiones y el sistema de archivos.

Una prueba de tres segundos con corrección de contactos generó unos 45 MB de datos de trabajo, incluidas las exportaciones. Reserva espacio adicional para grabaciones más largas.

Se probaron dos tomas locales de 90 y 30 fotogramas y la reimportación de FBX en Blender 4.5. Se utilizó la versión de RGB MoCap para Windows con el manifiesto del 2026-11-25. Los cambios en la interfaz de línea de comandos o en el formato de la caché SOMA pueden requerir ajustes en MotionKit.

MotionKit funciona sin Unreal Editor, Houdini, Kimodo, MotionBricks ni Cascadeur.
