from django.db import connection, transaction

from .models import Producto


PRODUCTOS_DE_MUESTRA = (
    {
        "nombre": "Laptop profesional 14 pulgadas 16GB",
        "descripcion": "Notebook empresarial de 14 pulgadas, 16 GB de RAM y SSD.",
        "categoria": "Electrónica y Cómputo",
        "precio": "899990.00",
        "stock": 4,
    },
    {
        "nombre": "Monitor 27 pulgadas 4K UHD IPS",
        "descripcion": "Monitor 4K UHD de 27 pulgadas con panel IPS y soporte ajustable.",
        "categoria": "Electrónica y Cómputo",
        "precio": "329990.00",
        "stock": 5,
    },
    {
        "nombre": "Tablet 11 pulgadas 128GB",
        "descripcion": "Tablet Wi-Fi de 11 pulgadas con 128 GB de almacenamiento.",
        "categoria": "Electrónica y Cómputo",
        "precio": "289990.00",
        "stock": 12,
    },
    {
        "nombre": "SSD NVMe 1TB",
        "descripcion": "Unidad de estado sólido NVMe de 1 TB para equipos compatibles.",
        "categoria": "Electrónica y Cómputo",
        "precio": "79990.00",
        "stock": 20,
    },
    {
        "nombre": "Webcam Full HD con micrófono",
        "descripcion": "Cámara web 1080p con micrófono integrado y cubierta de privacidad.",
        "categoria": "Electrónica y Cómputo",
        "precio": "34990.00",
        "stock": 16,
    },
    {
        "nombre": "Teclado mecánico TKL switches rojos",
        "descripcion": "Teclado mecánico compacto con switches lineales y conexión USB.",
        "categoria": "Electrónica y Cómputo",
        "precio": "64990.00",
        "stock": 18,
    },
    {
        "nombre": "Mouse inalámbrico ergonómico",
        "descripcion": "Mouse óptico inalámbrico con diseño ergonómico y receptor USB.",
        "categoria": "Electrónica y Cómputo",
        "precio": "24990.00",
        "stock": 28,
    },
    {
        "nombre": "Silla ergonómica con soporte lumbar",
        "descripcion": "Silla de oficina regulable con respaldo de malla y soporte lumbar.",
        "categoria": "Mobiliario de Oficina",
        "precio": "219990.00",
        "stock": 3,
    },
    {
        "nombre": "Escritorio regulable eléctrico 140cm",
        "descripcion": "Escritorio elevable eléctrico de 140 cm con memoria de altura.",
        "categoria": "Mobiliario de Oficina",
        "precio": "399990.00",
        "stock": 4,
    },
    {
        "nombre": "Archivador metálico de 4 cajones",
        "descripcion": "Archivador de oficina con cuatro cajones y sistema antivuelco.",
        "categoria": "Mobiliario de Oficina",
        "precio": "149990.00",
        "stock": 11,
    },
    {
        "nombre": "Lámpara LED de escritorio regulable",
        "descripcion": "Lámpara LED con intensidad regulable y puerto de carga USB.",
        "categoria": "Mobiliario de Oficina",
        "precio": "29990.00",
        "stock": 22,
    },
    {
        "nombre": "Soporte de monitor con brazo articulado",
        "descripcion": "Brazo articulado de escritorio compatible con monitores VESA.",
        "categoria": "Mobiliario de Oficina",
        "precio": "54990.00",
        "stock": 13,
    },
    {
        "nombre": "Apoya pies ergonómico para oficina",
        "descripcion": "Reposapiés antideslizante con inclinación ajustable.",
        "categoria": "Mobiliario de Oficina",
        "precio": "45990.00",
        "stock": 8,
    },
    {
        "nombre": "Impresora láser multifunción WiFi",
        "descripcion": "Impresora monocromática con escáner, copia y conexión Wi-Fi.",
        "categoria": "Papelería e Insumos",
        "precio": "159990.00",
        "stock": 6,
    },
    {
        "nombre": "Resma de papel carta 500 hojas",
        "descripcion": "Papel blanco tamaño carta de 75 g/m² para impresión diaria.",
        "categoria": "Papelería e Insumos",
        "precio": "4990.00",
        "stock": 40,
    },
    {
        "nombre": "Resma de papel oficio 500 hojas",
        "descripcion": "Papel blanco tamaño oficio de 75 g/m² para oficina.",
        "categoria": "Papelería e Insumos",
        "precio": "6490.00",
        "stock": 32,
    },
    {
        "nombre": "Carpetas archivadoras tamaño oficio",
        "descripcion": "Pack de carpetas archivadoras tamaño oficio con lomo reforzado.",
        "categoria": "Papelería e Insumos",
        "precio": "7990.00",
        "stock": 21,
    },
    {
        "nombre": "Marcadores para pizarra 4 colores",
        "descripcion": "Set de cuatro marcadores de borrado en seco para pizarra blanca.",
        "categoria": "Papelería e Insumos",
        "precio": "8990.00",
        "stock": 6,
    },
    {
        "nombre": "Cuaderno ejecutivo tapa dura",
        "descripcion": "Cuaderno tamaño A5 de tapa dura con hojas rayadas.",
        "categoria": "Papelería e Insumos",
        "precio": "5990.00",
        "stock": 28,
    },
    {
        "nombre": "Tóner láser negro alta capacidad",
        "descripcion": "Cartucho de tóner negro de alto rendimiento para impresoras láser.",
        "categoria": "Papelería e Insumos",
        "precio": "69990.00",
        "stock": 5,
    },
    {
        "nombre": "Router WiFi 6 doble banda",
        "descripcion": "Router Wi-Fi 6 de doble banda con cuatro puertos Gigabit.",
        "categoria": "Redes y Conectividad",
        "precio": "129990.00",
        "stock": 4,
    },
    {
        "nombre": "Switch Gigabit de 8 puertos",
        "descripcion": "Switch de escritorio no administrable con ocho puertos Gigabit.",
        "categoria": "Redes y Conectividad",
        "precio": "79990.00",
        "stock": 12,
    },
    {
        "nombre": "Cable patch cord Cat6 2 metros",
        "descripcion": "Cable de red Cat6 de 2 m con conectores RJ45 moldeados.",
        "categoria": "Redes y Conectividad",
        "precio": "4990.00",
        "stock": 50,
    },
    {
        "nombre": "Adaptador USB-C a HDMI 4K",
        "descripcion": "Adaptador USB-C a HDMI compatible con salida de video 4K.",
        "categoria": "Redes y Conectividad",
        "precio": "21990.00",
        "stock": 9,
    },
    {
        "nombre": "Repetidor de señal WiFi doble banda",
        "descripcion": "Extensor inalámbrico de doble banda para ampliar cobertura Wi-Fi.",
        "categoria": "Redes y Conectividad",
        "precio": "84990.00",
        "stock": 7,
    },
    {
        "nombre": "Auriculares inalámbricos con cancelación de ruido",
        "descripcion": "Auriculares Bluetooth con micrófono y cancelación activa de ruido.",
        "categoria": "Audio, Seguridad y Cafetería",
        "precio": "79990.00",
        "stock": 13,
    },
    {
        "nombre": "Cámara de seguridad IP 2K interior",
        "descripcion": "Cámara IP 2K con visión nocturna, detección de movimiento y Wi-Fi.",
        "categoria": "Audio, Seguridad y Cafetería",
        "precio": "109990.00",
        "stock": 4,
    },
    {
        "nombre": "UPS respaldo de energía 1000VA",
        "descripcion": "UPS de 1000 VA con regulación de voltaje y respaldo para equipos.",
        "categoria": "Audio, Seguridad y Cafetería",
        "precio": "139990.00",
        "stock": 3,
    },
    {
        "nombre": "Cafetera expreso automática",
        "descripcion": "Cafetera automática para espresso con depósito de agua extraíble.",
        "categoria": "Audio, Seguridad y Cafetería",
        "precio": "249990.00",
        "stock": 8,
    },
    {
        "nombre": "Dispensador de agua frío y caliente",
        "descripcion": "Dispensador de agua de sobremesa con funciones frío y caliente.",
        "categoria": "Audio, Seguridad y Cafetería",
        "precio": "189990.00",
        "stock": 6,
    },
)


def _lock_seed_transaction():
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [1397040452])


def _create_missing_sample_products():
    created_count = 0
    existing_count = 0

    for producto in PRODUCTOS_DE_MUESTRA:
        _, created = Producto.objects.get_or_create(
            nombre=producto["nombre"],
            defaults={
                "descripcion": producto["descripcion"],
                "categoria": producto["categoria"],
                "precio": producto["precio"],
                "stock": producto["stock"],
            },
        )
        if created:
            created_count += 1
        else:
            existing_count += 1

    return created_count, existing_count


def seed_sample_products():
    with transaction.atomic():
        _lock_seed_transaction()
        return _create_missing_sample_products()


def seed_sample_products_if_inventory_is_sparse():
    with transaction.atomic():
        _lock_seed_transaction()
        if Producto.objects.count() >= 25:
            return 0, 0
        return _create_missing_sample_products()
