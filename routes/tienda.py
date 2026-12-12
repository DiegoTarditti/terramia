import os
from flask import Blueprint, render_template, request, abort, current_app
from database import Producto, Categoria
from paleta import COLORES, MAX_COLORES, config_partes, sin_colores

tienda_bp = Blueprint('tienda', __name__)


@tienda_bp.route('/')
def index():
    # La portada muestra el catálogo (mismos productos que /catalogo, sin bijouterie).
    bijouterie = Categoria.query.filter_by(slug='bijouterie').first()
    q = Producto.query.filter_by(activo=True)
    if bijouterie:
        q = q.filter(Producto.categoria_id != bijouterie.id)
    destacados = q.order_by(Producto.destacado.desc(), Producto.nombre).limit(12).all()
    categorias = Categoria.query.order_by(Categoria.orden).all()
    return render_template('index.html', destacados=destacados, categorias=categorias)


@tienda_bp.route('/catalogo')
def catalogo():
    categorias = Categoria.query.filter(Categoria.slug != 'bijouterie').order_by(Categoria.orden).all()
    cat_slug = request.args.get('cat', '')
    q = request.args.get('q', '').strip()

    bijouterie = Categoria.query.filter_by(slug='bijouterie').first()
    query = Producto.query.filter_by(activo=True)
    if bijouterie:
        query = query.filter(Producto.categoria_id != bijouterie.id)

    if cat_slug:
        cat = Categoria.query.filter_by(slug=cat_slug).first()
        if cat:
            query = query.filter_by(categoria_id=cat.id)

    if q:
        query = query.filter(Producto.nombre.ilike(f'%{q}%'))

    precio = request.args.get('precio', '')
    if precio == '0-5000':
        query = query.filter(Producto.precio <= 5000)
    elif precio == '5000-10000':
        query = query.filter(Producto.precio > 5000, Producto.precio <= 10000)
    elif precio == '10000+':
        query = query.filter(Producto.precio > 10000)

    productos = query.order_by(Producto.destacado.desc(), Producto.nombre).all()
    cat_activa = cat_slug

    return render_template('catalogo.html', productos=productos, categorias=categorias,
                           cat_activa=cat_activa, q=q)


@tienda_bp.route('/producto/<int:id>')
def producto(id):
    p = Producto.query.filter_by(id=id, activo=True).first_or_404()
    relacionados = Producto.query.filter(
        Producto.categoria_id == p.categoria_id,
        Producto.id != p.id,
        Producto.activo == True
    ).limit(4).all()
    complementarios = Producto.query.filter(
        Producto.categoria_id != p.categoria_id,
        Producto.activo == True
    ).limit(3).all()
    return render_template('producto.html', producto=p, relacionados=relacionados,
                           complementarios=complementarios, colores=COLORES, max_colores=MAX_COLORES,
                           partes=config_partes(p.nombre), sin_colores=sin_colores(p.nombre))


@tienda_bp.route('/nosotros')
def nosotros():
    return render_template('nosotros.html')


@tienda_bp.route('/gift-card')
def gift_card():
    # Si Rocío deja el diseño en static/img/gift-card.(png|webp|jpg) se muestra solo.
    imagen = next((f'img/gift-card.{ext}' for ext in ('webp', 'png', 'jpg', 'jpeg')
                   if os.path.exists(os.path.join(current_app.static_folder, 'img', f'gift-card.{ext}'))), None)
    return render_template('gift-card.html', imagen=imagen)


@tienda_bp.route('/guia-de-compras')
def guia_compras():
    return render_template('guia-compras.html')


@tienda_bp.route('/preguntas-frecuentes')
def preguntas_frecuentes():
    return render_template('preguntas-frecuentes.html')


@tienda_bp.route('/metodos-de-pago')
def metodos_pago():
    return render_template('metodos-pago.html')


@tienda_bp.route('/politicas-de-devolucion')
def politicas_devolucion():
    return render_template('politicas-devolucion.html')
