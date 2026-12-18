# Proyecto Ebike: motor central CYC X1 Pro Gen 2 + diseños 3D

Resumen de todo lo hablado en el chat (octubre 2026).

## 1. El kit
- CYC X1 Pro Gen 2 de segunda mano (Wallapop, 500 €), con controladora ASI BAC2000.
- Pantalla APT 750C muerta, acelerador de pulgar roto y sensor de par con un pin del conector Julet de 6 pines roto.
- Reductora planetaria 1:6 con embrague de una vía a la salida y cadena dorada 219H.

## 2. Lo que ya está resuelto
- **Pantalla desactivada** con la app Kilowatt (beta) en el iPhone. Con eso el motor arranca.
- **Orden de fases correcto (combinación 4):** azul en U, amarillo en V, rojo en W.
  - La combinación 1 giraba al revés: el embrague patinaba y calentaba la reductora.
  - La combinación 6 hacía clic.
- **Sensores Hall:** están bien.
- **"Throttle voltage outside range":** lo daba el acelerador de pulgar roto, no el sensor de par.
- **Acelerador:** se usa el de la bici de 2 kW, empalmado.

## 3. Pendiente
- Cambiar la grasa de la reductora por Molykote BR2 Plus, que es la que usa CYC.
- Limitar la corriente de batería en Kilowatt a 60 A o menos, por la BMS.
- Aislar bien el empalme del acelerador.
- Pantalla nueva (750C) y volver a activarla en Kilowatt.
- Tapa izquierda del eje: no apareció entre las piezas.

## 4. Pedalier y montaje (manual oficial X1 Pro Gen 2, montaje BSA)
- El motor admite cajas BSA de 68 a 83 mm.
  - 68 mm: espaciadores de 7 + 5 mm a la izquierda y 3 mm a la derecha.
  - 73 mm: 7 mm a la izquierda y 3 mm a la derecha.
  - Hueco final entre placas: 83 mm.
- Canyon Spectral AL 8.0: es Pressfit 92, sin rosca, así que el motor no entra directo.
- Orden de montaje:
  1. Cazoleta derecha (rosca al revés).
  2. Cazoleta izquierda (la del cable, que lleva el sensor de par).
  3. Eje metido por la derecha.
  4. Tapa izquierda.
  5. Cadena dorada.
  6. Plato: la cadena dorada va en el plato de fuera, 63T 219H. Si cuesta, se quitan los 5 tornillos avellanados, se pone la cadena y se vuelven a poner.
  7. Tapa derecha.
  8. Bielas con su tornillo.
- Piezas que sobran: el segundo eje (el que tiene cinta negra) y la cazoleta corta de rosca.
- Herramientas:
  - Extractor de bielas de Decathlon: compatible con cuadradillo, Octalink e ISIS.
  - Allen de 10 para los tornillos de biela, según el manual.

## 5. Diseños 3D (carpeta STL)
- **caja_pedalier_BSA_83mm_holgura_0.3 / 0.5 / 0.7.stl**
  - Caja falsa de 83 mm para probar el motor en banco, sin espaciadores.
  - Diámetro exterior 46 mm, rosca BSA de 28 mm en cada lado.
  - La ranura va en el lado de la cadena, con la rosca al revés.
- **caja_pedalier_BSA_91.5mm_holgura_0.3 / 0.5 / 0.7.stl**
  - Igual, pero con el ancho de la Canyon (Pressfit 92).
  - No cabe entre las placas del motor.
- **anillos_prueba_rosca_BSA_3_holguras.stl**
  - 6 anillos para elegir la holgura. La altura indica cuál es: 10 mm = 0,3, 12 mm = 0,5 y 14 mm = 0,7.
  - Los que tienen ranura son de rosca al revés (lado de la cadena).
- Cómo imprimir: PETG, de pie con la ranura arriba, capa de 0,2 mm, 5 paredes, relleno al 50 % y sin soportes.
- Al apretar: firme, pero sin la fuerza de un pedalier de verdad. Es solo para pruebas en banco.

## 6. Próxima bici: Kona Lava Dome talla L (29")
- Pedalier de 73 mm, casi seguro de rosca BSA: el CYC entraría con espaciadores de 7 y 3 mm.
- Atrás lleva 135 mm con cierre rápido. Para la rueda de 26" con motor de buje:
  - El motor debe medir 135 mm.
  - Brazos de anclaje del eje obligatorios.
  - Disco de 160 mm.
  - Cubierta de 2,3" a 2,6" como mucho.
  - Mirar si el motor lleva piñones de 7 velocidades: el mando de 9 no cambiaría bien.
  - La bici queda unos 3 cm más baja atrás.
- Kona recomienda la talla L para 1,80–1,85 m y la M para 1,65–1,78 m.

## Fuentes
- [Manual X1 Pro Gen 2 (CYC)](https://www.cycmotor.com/_files/ugd/b13a26_3a1d57ccb68e480a999da0d58ab943ff.pdf)
- [Kona Lava Dome](https://en-eu.konaworld.com/products/lava-dome-37)
- [Medidas de pedalier Canyon](https://www.canyon.com/en-rs/support-articles/bottom-bracket-measurements.html)
- [Extractor de bielas Decathlon](https://decathlon.ch/en/p/extracteur-manivelle-velo/_/R-p-100521)
