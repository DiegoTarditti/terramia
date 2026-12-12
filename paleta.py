# Paleta de colores de Terramia. El cliente ve solo el nombre; el código es el del ENGOBE (planilla, hoja
# COMPRAS) y aparece únicamente en el pedido que le llega a Rocío por WhatsApp. El orden es el de la foto "paleta-colores.png" (1 a 13):
# el índice (0-12) es lo que se guarda en el carrito, así que no reordenar sin migrar sesiones.
COLORES = [
    {'nombre': 'Rosa pálido', 'codigo': '2885', 'hex': '#F4B8C1'},
    {'nombre': 'Rojo coral', 'codigo': '2866', 'hex': '#E05A4B'},
    {'nombre': 'Naranja', 'codigo': '2868', 'hex': '#D4651A'},
    {'nombre': 'Beige', 'codigo': '2858', 'hex': '#C9B99A'},
    {'nombre': 'Limón', 'codigo': '2869', 'hex': '#F5E642'},
    {'nombre': 'Amarillo', 'codigo': '2841', 'hex': '#E8C619'},
    {'nombre': 'Ocre', 'codigo': '2849', 'hex': '#D4C08A'},
    {'nombre': 'Berenjena', 'codigo': '3009', 'hex': '#4A1A3C'},
    {'nombre': 'Rosa viejo', 'codigo': '2884', 'hex': '#C49090'},
    {'nombre': 'Azul cobalto', 'codigo': '2848', 'hex': '#2A5EA8'},
    {'nombre': 'Verde', 'codigo': '2874', 'hex': '#8FBD72'},
    {'nombre': 'Gris', 'codigo': '2857', 'hex': '#C0C0C8'},
    {'nombre': 'Turquesa fuerte', 'codigo': '3011', 'hex': '#2AB5B8'},
]
MAX_COLORES = 4

# Piezas donde el cliente elige colores por PARTE (en vez de "hasta 4 colores").
# Se reconocen por una palabra del nombre de la pieza (en minúsculas). Los índices son 0-12 de COLORES.
# Excluidos de la lechuza: Beige, Amarillo, Ocre y Gris. (Verde oscuro 3003 no está en la paleta, a propósito.)
PIEZAS_POR_PARTES = {
    'lechuza': {
        'partes': [
            {'clave': 'cuerpo',   'titulo': 'Color del cuerpo'},
            {'clave': 'plumitas', 'titulo': 'Color de las plumitas'},
        ],
        'excluidos': [3, 5, 6, 11],
        'aviso': 'El pico es gris y los ojos y las alas son iguales en todas.',
    },
}


def config_partes(nombre):
    """Config de colores por parte para esa pieza, o None si usa la selección general."""
    n = (nombre or '').lower()
    for palabra, cfg in PIEZAS_POR_PARTES.items():
        if palabra in n:
            permitidos = [i for i in range(len(COLORES)) if i not in cfg['excluidos']]
            return {**cfg, 'permitidos': permitidos}
    return None


# Piezas que se venden "tal cual la foto" (la que está en stock): sin selector de colores.
# Si alguien quiere otro color, consulta por WhatsApp. Se reconocen por una palabra del nombre.
PIEZAS_SIN_COLORES = ('portaespiral', 'bandeja', 'portasahumerio')


def sin_colores(nombre):
    n = (nombre or '').lower()
    return any(palabra in n for palabra in PIEZAS_SIN_COLORES)
