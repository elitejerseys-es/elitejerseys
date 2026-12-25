from pathlib import Path
from PIL import Image, ImageOps
import sys

RAIZ = Path(__file__).resolve().parent
ORIGEN = RAIZ / "public/camisetas/otros/nba"
DESTINO = RAIZ / "public/miniaturas/otros/nba"

ANCHO = 800
ALTO = 600
SEPARACION = 4
FONDO = (238, 238, 238)
CALIDAD = 85

APLICAR = "--aplicar" in sys.argv

if not ORIGEN.is_dir() or not DESTINO.is_dir():
    raise SystemExit("ERROR: No encuentro las carpetas NBA.")

equipos = sorted(p for p in ORIGEN.iterdir() if p.is_dir())

total = 0
dobles = 0
individuales = 0
errores = 0

for equipo in equipos:

    print(f"\n--- {equipo.name.upper()} ---")

    carpetas = sorted(
        p for p in equipo.glob("camisetas-*") if p.is_dir()
    )

    for carpeta in carpetas:

        total += 1
        ruta = carpeta.relative_to(ORIGEN)

        frontal = carpeta / "01.webp"
        trasera = carpeta / "02.webp"

        destino = DESTINO / ruta / "01.webp"
        temporal = destino.with_name("01.temporal.webp")

        if not frontal.is_file():
            errores += 1
            print(f"ERROR: Falta 01.webp: {ruta}")
            continue

        try:
            if trasera.is_file():
                fotos = [frontal, trasera]
                tipo = "DOBLE"
            else:
                fotos = [frontal]
                tipo = "INDIVIDUAL"

            lienzo = Image.new("RGB", (ANCHO, ALTO), FONDO)

            if len(fotos) == 2:

                ancho_foto = (ANCHO - SEPARACION) // 2

                for indice, foto in enumerate(fotos):

                    with Image.open(foto) as imagen:
                        imagen = ImageOps.exif_transpose(imagen)
                        imagen = imagen.convert("RGB")

                        imagen = ImageOps.fit(
                            imagen,
                            (ancho_foto, ALTO),
                            method=Image.Resampling.LANCZOS,
                            centering=(0.5, 0.5)
                        )

                        x = indice * (ancho_foto + SEPARACION)
                        lienzo.paste(imagen, (x, 0))

            else:

                with Image.open(frontal) as imagen:
                    imagen = ImageOps.exif_transpose(imagen)
                    imagen = imagen.convert("RGB")

                    imagen.thumbnail(
                        (ANCHO, ALTO),
                        Image.Resampling.LANCZOS
                    )

                    x = (ANCHO - imagen.width) // 2
                    y = (ALTO - imagen.height) // 2

                    lienzo.paste(imagen, (x, y))

            if APLICAR:

                destino.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                lienzo.save(
                    temporal,
                    "WEBP",
                    quality=CALIDAD,
                    method=6
                )

                with Image.open(temporal) as prueba:
                    prueba.verify()

                temporal.replace(destino)

            if tipo == "DOBLE":
                dobles += 1
            else:
                individuales += 1

            print(f"{tipo}: {ruta}")

        except Exception as error:

            errores += 1

            if APLICAR:
                temporal.unlink(missing_ok=True)

            print(f"ERROR: {ruta}: {error}")

print("\n" + "=" * 50)
print("RESUMEN FINAL NBA")
print("=" * 50)
print(f"Equipos encontrados: {len(equipos)}")
print(f"Camisetas totales: {total}")
print(f"Miniaturas dobles: {dobles}")
print(f"Miniaturas individuales: {individuales}")
print(f"Errores: {errores}")

if APLICAR:
    print("GENERACION COMPLETADA")
else:
    print("SIMULACION COMPLETADA")
    print("No se ha modificado ningun archivo.")