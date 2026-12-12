import urllib.parse
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify, current_app, flash
from database import Producto
from paleta import COLORES, MAX_COLORES, config_partes, sin_colores

carrito_bp = Blueprint('carrito', __name__)

# El carrito vive en la sesión: {clave: cantidad}.
# La clave es "<id>" (sin colores), "<id>:<i,j,k>" (colores generales, índices ordenados) o
# "<id>:cuerpo-3_plumitas-8" (colores por parte, p. ej. la lechuza). Así la misma pieza con otros
# colores es otra línea del carrito.


def _get_carrito():
    return session.get('carrito', {})


def _save_carrito(carrito):
    session['carrito'] = carrito
    session.modified = True


def _clave(pid, sel):
    """sel: lista de (parte|None, índice de color)."""
    if not sel:
        return str(pid)
    if sel[0][0]:
        return f"{pid}:" + "_".join(f"{parte}-{i}" for parte, i in sel)
    return f"{pid}:" + ",".join(str(i) for _, i in sel)


def _parse_clave(clave):
    """Devuelve (id_producto, [(parte|None, índice válido)]). Lanza ValueError si la clave no sirve."""
    pid, _, resto = str(clave).partition(':')
    sel = []
    if '-' in resto:
        for tok in resto.split('_'):
            parte, _, i = tok.partition('-')
            if parte and i.isdigit() and int(i) < len(COLORES):
                sel.append((parte, int(i)))
    else:
        idx = sorted({int(x) for x in resto.split(',') if x.strip().isdigit() and int(x) < len(COLORES)})
        sel = [(None, i) for i in idx[:MAX_COLORES]]
    return int(pid), sel


def _colores_form(valores):
    """Limpia los colores que llegan del formulario: enteros válidos, sin repetir, hasta MAX_COLORES."""
    out = set()
    for v in valores:
        try:
            i = int(v)
        except (TypeError, ValueError):
            continue
        if 0 <= i < len(COLORES):
            out.add(i)
    return [(None, i) for i in sorted(out)[:MAX_COLORES]]


def _colores_por_parte(cfg, form):
    """Un color por cada parte, solo entre los permitidos. None si falta alguno o es inválido."""
    sel = []
    for parte in cfg['partes']:
        try:
            i = int(form.get('color_' + parte['clave'], ''))
        except (TypeError, ValueError):
            return None
        if i not in cfg['permitidos']:
            return None
        sel.append((parte['clave'], i))
    return sel


def _otras_unidades(carrito, pid, clave_propia):
    """Unidades de esa pieza en las demás líneas (el stock se reparte entre todas sus variantes)."""
    total = 0
    for k, q in carrito.items():
        if k == clave_propia:
            continue
        try:
            if _parse_clave(k)[0] == pid:
                total += q
        except ValueError:
            pass
    return total


def _titulo_parte(cfg, clave):
    """'Cuerpo' / 'Plumitas' a partir del título de la parte."""
    if cfg:
        for x in cfg['partes']:
            if x['clave'] == clave:
                return x['titulo'].replace('Color del ', '').replace('Color de las ', '').capitalize()
    return clave.capitalize()


def _carrito_items():
    carrito = _get_carrito()
    if not carrito:
        return [], 0, 0
    lineas = []
    for clave, qty in carrito.items():
        try:
            pid, sel = _parse_clave(clave)
        except ValueError:
            continue
        lineas.append((clave, pid, sel, qty))
    ids = {pid for _, pid, _, _ in lineas}
    productos = {p.id: p for p in Producto.query.filter(Producto.id.in_(ids)).all()} if ids else {}
    items = []
    total = 0
    cantidad_total = 0
    for clave, pid, sel, qty in lineas:
        p = productos.get(pid)
        if p and p.activo:
            subtotal = float(p.precio) * qty
            cfg = config_partes(p.nombre)
            colores = [{**COLORES[i], 'parte': _titulo_parte(cfg, parte) if parte else None} for parte, i in sel]
            items.append({'key': clave, 'producto': p, 'cantidad': qty, 'subtotal': subtotal, 'colores': colores})
            total += subtotal
            cantidad_total += qty
    return items, total, cantidad_total


@carrito_bp.route('/carrito')
def ver_carrito():
    items, total, cantidad_total = _carrito_items()
    return render_template('carrito.html', items=items, total=total, cantidad_total=cantidad_total)


@carrito_bp.route('/carrito/agregar/<int:id>', methods=['POST'])
def agregar(id):
    p = Producto.query.filter_by(id=id, activo=True).first_or_404()
    carrito = _get_carrito()
    cfg = config_partes(p.nombre)
    if cfg:
        sel = _colores_por_parte(cfg, request.form)
        if sel is None:
            flash('Elegí el color del cuerpo y el de las plumitas antes de agregar al carrito.', 'error')
            return redirect(url_for('tienda.producto', id=id))
    elif sin_colores(p.nombre):
        sel = []   # se vende la pieza de la foto: no hay elección de color
    else:
        sel = _colores_form(request.form.getlist('colores'))
    clave = _clave(id, sel)
    try:
        pedido = max(1, int(request.form.get('cantidad', 1)))
    except (TypeError, ValueError):
        pedido = 1
    antes = carrito.get(clave, 0)
    qty_nueva = antes + pedido
    # Respetar stock si está definido (se reparte entre todas las variantes de color de la pieza)
    if p.stock is not None:
        qty_nueva = min(qty_nueva, p.stock - _otras_unidades(carrito, id, clave))
    if qty_nueva > 0:
        carrito[clave] = qty_nueva
    _save_carrito(carrito)
    agregado = qty_nueva > antes
    if agregado:
        mensaje, categoria = f'Agregaste «{p.nombre}» a tu carrito.', 'ok'
    else:
        mensaje, categoria = f'No quedan más unidades de «{p.nombre}» para sumar.', 'error'
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        _, _, cantidad_total = _carrito_items()
        return jsonify({'ok': True, 'agregado': agregado, 'mensaje': mensaje,
                        'cantidad_total': cantidad_total, 'carrito_url': url_for('carrito.ver_carrito')})
    flash(mensaje, categoria)
    return redirect(request.referrer or url_for('tienda.catalogo'))


@carrito_bp.route('/carrito/quitar', methods=['POST'])
def quitar():
    carrito = _get_carrito()
    carrito.pop(request.form.get('key', ''), None)
    _save_carrito(carrito)
    return redirect(url_for('carrito.ver_carrito'))


@carrito_bp.route('/carrito/actualizar', methods=['POST'])
def actualizar():
    carrito = _get_carrito()
    for campo, val in request.form.items():
        if not campo.startswith('qty_'):
            continue
        clave = campo[4:]
        if clave not in carrito:
            continue
        try:
            pid, _ = _parse_clave(clave)
            qty = int(val)
        except (ValueError, TypeError):
            continue
        if qty <= 0:
            carrito.pop(clave, None)
            continue
        p = Producto.query.get(pid)
        if p and p.activo:
            if p.stock is not None:
                qty = min(qty, p.stock - _otras_unidades(carrito, pid, clave))
            if qty > 0:
                carrito[clave] = qty
            else:
                carrito.pop(clave, None)
    _save_carrito(carrito)
    return redirect(url_for('carrito.ver_carrito'))


@carrito_bp.route('/carrito/checkout-whatsapp')
def checkout_whatsapp():
    items, total, _ = _carrito_items()
    if not items:
        return redirect(url_for('carrito.ver_carrito'))

    lineas = ['Hola Terramia! Quiero hacer el siguiente pedido:\n']
    for item in items:
        p = item['producto']
        if not item['colores']:
            colores = ''
        elif item['colores'][0]['parte']:
            colores = ' [' + ' · '.join(f"{c['parte']}: {c['nombre']} ({c['codigo']})" for c in item['colores']) + ']'
        else:
            colores = ' [Colores: ' + ', '.join(f"{c['nombre']} ({c['codigo']})" for c in item['colores']) + ']'
        subtotal = f"${int(item['subtotal']):,}".replace(',', '.')
        lineas.append(f"• {item['cantidad']} × {p.nombre}{colores} ({p.precio_fmt} c/u) → {subtotal}")

    lineas.append(f'\n*Total: ${int(total):,}*'.replace(',', '.'))
    lineas.append('\n¿Tienen disponibilidad? ¡Muchas gracias!')

    mensaje = '\n'.join(lineas)
    numero = current_app.config['WHATSAPP_NUMBER']
    url = f"https://wa.me/{numero}?text={urllib.parse.quote(mensaje)}"
    return redirect(url)
