#!/usr/bin/env python3
"""Build the Spanish version of the NorWeb site from index.html + Clau's translation.
Replacements are full visible-text chunks (longest first), with entity-variant fallbacks.
The Google Form iframe URL is swapped for the Spanish form's embed URL (es_form below).
"""
import re, sys, urllib.parse, pathlib

BASE = pathlib.Path('/home/hatch/workspace/norweb-studio-site')
src = (BASE / 'index.html').read_text(encoding='utf-8')

PAIRS = [
    # title / meta
    ("NorWeb Studio — Websites for Small Businesses in South Lake Tahoe",
     "NorWeb Studio — Páginas web para pequeños negocios en South Lake Tahoe"),
    ("NorWeb Studio builds complete websites and Google presence for small businesses in South Lake Tahoe & Stateline. Free demo first, custom quote, live in 5 business days, 100% yours.",
     "NorWeb Studio crea páginas web completas y presencia en Google para pequeños negocios en South Lake Tahoe y Stateline. Demo gratis primero, cotización a tu medida, lista en 5 días hábiles, 100% tuya."),
    # nav
    ("Live demos", "Demos en vivo"),
    ("What's included", "Qué incluye"),
    ("How it works", "Cómo funciona"),
    ("Free quote", "Cotización gratis"),
    ("Read the FAQ", "Lee las preguntas frecuentes"),
    ("FAQ", "Preguntas frecuentes"),
    ("Get my free demo", "Quiero mi demo gratis"),
    ("Get your free demo — NorWeb Studio", "Pide tu demo gratis — NorWeb Studio"),
    ("Get your free demo", "Pide tu demo gratis"),
    # hero
    ("New studio · 100% online · South Lake Tahoe & Stateline",
     "Estudio nuevo · 100% en línea · South Lake Tahoe y Stateline"),
    ("Your customers are searching on Google.", "Tus clientes te están buscando en Google."),
    ("Can they", "¿Te"),
    ("find you?", "encuentran?"),
    ("If your business has no website, the answer is probably no. We build you a",
     "Si tu negocio no tiene página web, lo más probable es que no. Te hacemos una"),
    ("complete website plus your full Google presence", "página web completa y toda tu presencia en Google"),
    ("— Maps, Search, Business Profile — with a free demo first and a custom quote made for your business, live in five business days. And it's",
     "— Maps, Búsqueda y Perfil de Negocio — con una demo gratis primero y una cotización hecha para tu negocio, lista en cinco días hábiles. Y es"),
    ("100% yours", "100% tuya"),
    ("See live demos", "Ver demos en vivo"),
    ("▶ Watch the 1-minute video", "▶ Mira el video de 1 minuto"),
    ("— no surprises", ", sin sorpresas"),
    ("Live in", "Lista en"),
    ("≤ 5 business days", "máximo 5 días hábiles"),
    ("You own", "Todo es"),
    ("everything", "tuyo"),
    ("Complete website", "Página web completa"),
    ("Found on Google", "Aparece en Google"),
    ("Your business shows up on Maps & Search with your hours, photos, and a contact button — so a search turns into a call.",
     "Tu negocio sale en Maps y en la Búsqueda con tu horario, tus fotos y un botón de contacto, para que una búsqueda se convierta en una llamada."),
    ("The goal: customers find YOU first", "La meta: que los clientes te encuentren a TI primero"),
    ("Watch: how it works in 60 seconds", "Mira: cómo funciona en 60 segundos"),
    ("Opens on Facebook · No sign-up needed to watch", "Se abre en Facebook · No necesitas cuenta para verlo"),
    # honesty
    ("Straight with you", "Hablamos claro"),
    ("We're a new studio — and we'd rather show you than tell you",
     "Somos un estudio nuevo, y preferimos mostrarte en vez de contarte"),
    ("No inflated claims, no fake reviews. We're new, we're local to the Tahoe basin, and we work 100% online. So instead of promises, we built",
     "Sin promesas infladas ni reseñas falsas. Somos nuevos, somos de la zona del lago Tahoe y trabajamos 100% en línea. Por eso, en lugar de promesas, hicimos"),
    ("five complete demo websites", "cinco páginas web de demostración completas"),
    ("— a taqueria, a coffee shop, a salon, a retail store — that you can open right now and judge with your own eyes.",
     "— una taquería, una cafetería, un salón de belleza y una tienda — que puedes abrir ahora mismo y juzgar con tus propios ojos."),
    ("The problem", "El problema"),
    ("People nearby search Google for what you sell. Without a website and a Google profile, they find your competitors instead.",
     "La gente de tu zona busca en Google lo que tú vendes. Si no tienes página web ni perfil en Google, encuentran a tu competencia."),
    ("The fix", "La solución"),
    ("A fast, mobile-friendly website + your business properly set up on Google Maps and Search, done for you in days — not months.",
     "Una página web rápida que funciona bien en el celular, más tu negocio bien configurado en Google Maps y en la Búsqueda. Nosotros lo hacemos por ti, en días, no en meses."),
    # what's included
    ("Everything a small business needs to be found — in one package",
     "Todo lo que un pequeño negocio necesita para que lo encuentren, en un solo paquete"),
    ("Your custom quote covers the website and the complete Google setup. No hourly billing, no upsells to get the basics working.",
     "Tu cotización cubre la página web y toda la configuración de Google. Sin cobro por hora y sin extras para que lo básico funcione."),
    ("A website that works on every phone", "Una página web que funciona en cualquier celular."),
    ("Most of your customers will find you on their phone. Your site is built mobile-first: fast, clear, and easy to tap, call, and visit.",
     "La mayoría de tus clientes te van a encontrar desde el celular. Tu página está hecha pensando primero en el celular: rápida, clara y fácil para tocar, llamar y visitar."),
    ("Your business on Google Maps & Search", "Tu negocio en Google Maps y en la Búsqueda."),
    ("We create and verify your Google Business Profile so you appear on the map with your hours, photos, and directions.",
     "Creamos y verificamos tu Perfil de Negocio de Google para que aparezcas en el mapa con tu horario, tus fotos y cómo llegar."),
    ("The technical Google setup, done", "La configuración técnica de Google, lista."),
    ("Search Console, sitemap, and indexing requests — the behind-the-scenes steps that help Google actually find and list your pages.",
     "Search Console, mapa del sitio y solicitudes de indexación: los pasos de fondo que ayudan a que Google encuentre y muestre tus páginas."),
    ("A contact button of YOUR choice", "Un botón de contacto a TU elección."),
    ("Call, WhatsApp, Telegram, Messenger — you pick how customers reach you. One tap on your site and they're talking to you.",
     "Llamada, WhatsApp, Telegram, Messenger: tú eliges cómo te contactan tus clientes. Un toque en tu página y ya están hablando contigo."),
    ("Your photos, menu & services", "Tus fotos, menú y servicios."),
    ("Send us what you have — photos, your menu, your price list, your services — and we present it cleanly so customers know exactly what you offer.",
     "Mándanos lo que tengas (fotos, menú, lista de precios, servicios) y lo presentamos de forma clara para que tus clientes sepan exactamente qué ofreces."),
    ("Updates handled for you", "Nosotros nos encargamos de los cambios."),
    ("New hours, new prices, new photos? With maintenance, you message us and we update it. Prefer DIY? You get full access and a short guide.",
     "¿Nuevo horario, nuevos precios, nuevas fotos? Con el mantenimiento, nos mandas un mensaje y lo actualizamos. ¿Prefieres hacerlo tú? Te damos acceso completo y una guía corta."),
    # how it works
    ("Three steps. No meetings, no tech talk, no office visits.",
     "Tres pasos. Sin reuniones, sin palabras técnicas, sin ir a ninguna oficina."),
    ("Everything happens by message or email — we're a fully online studio, and the whole process is built to take almost none of your time.",
     "Todo se hace por mensaje o correo. Somos un estudio 100% en línea y todo el proceso está pensado para quitarte casi nada de tiempo."),
    ("We talk about your business", "Hablamos de tu negocio"),
    ("Message or email us. We learn what you sell, who your customers are, and gather your photos, menu, or services.",
     "Escríbenos por mensaje o correo. Conocemos qué vendes y quiénes son tus clientes, y reunimos tus fotos, tu menú o tus servicios."),
    ("50% starts the work", "Con el 50% empezamos a trabajar"),
    ("— by bank transfer or check.", "; puedes pagar por transferencia bancaria o con cheque."),
    ("We build it — in your name", "La construimos, a nombre de tu negocio"),
    ("We build your website and set up your Google presence. Everything lives in",
     "Hacemos tu página web y configuramos tu presencia en Google. Todo queda en"),
    ("an account created in your business's name", "una cuenta creada a nombre de tu negocio"),
    (". At delivery you receive the email and password.", ". Al entregarla recibes el correo y la contraseña."),
    ("The remaining 50% is due on delivery.", "El otro 50% se paga en la entrega."),
    ("You're live — and you stay current", "Ya estás en línea, y siempre al día"),
    ("Your site is live in", "Tu página queda lista en"),
    ("at most 5 business days", "máximo 5 días hábiles"),
    (". Keep it updated with our optional maintenance, or update it yourself with your access and the short guide we give you. Your choice, always.",
     ". Mantenla al día con nuestro mantenimiento opcional, o actualízala tú con tu acceso y la guía corta que te damos. Tú decides, siempre."),
    ("The site is 100% yours — no lock-in, ever", "La página es 100% tuya, sin amarres"),
    ("Your account, your email, your password, your website. If you ever stop maintenance, you keep everything. We just stop making the updates.",
     "Tu cuenta, tu correo, tu contraseña, tu página. Si algún día dejas el mantenimiento, te quedas con todo. Solo dejamos de hacer los cambios."),
    # demos
    ("Don't take our word for it — click around", "No te quedes con nuestra palabra: pruébalos tú"),
    ("Concept demos — built with each business’s real public information to show our work. NorWeb Studio is not affiliated with the businesses shown.",
     "Demos de concepto, hechos con información pública real de cada negocio para mostrar nuestro trabajo. NorWeb Studio no tiene relación con los negocios que aparecen."),
    ("All demos", "Todos"),
    ("Food & drink", "Comida y bebida"),
    ("Beauty", "Belleza"),
    ("Retail", "Tiendas"),
    (">Taqueria<", ">Taquería<"),
    (">Coffee shop<", ">Cafetería<"),
    (">Salon<", ">Salón de belleza<"),
    ("Full menu, photos that sell the food, hours, location, and one-tap contact — everything a hungry customer searching \"tacos near me\" needs.",
     "Menú completo, fotos que antojan, horario, ubicación y contacto con un toque: todo lo que necesita un cliente con hambre que busca \"tacos cerca de mí\"."),
    ("View live demo", "Ver demo en vivo"),
    ("A warm, welcoming site for a local café — drinks menu, story, hours, and directions, designed to turn a Google search into a visit.",
     "Una página cálida y acogedora para un café local: menú de bebidas, su historia, horario y cómo llegar, pensada para que una búsqueda en Google termine en una visita."),
    ("Services and prices presented beautifully, with an easy way for new clients to reach out and book.",
     "Servicios y precios bien presentados, con una forma fácil de que los clientes nuevos escriban y hagan su cita."),
    ("A clean retail site that shows the store, the products, and exactly where to find it in Tahoe.",
     "Una página limpia para una tienda que muestra el local, los productos y exactamente dónde encontrarla en Tahoe."),
    ("Bold, appetite-first design with the menu front and center and contact one tap away.",
     "Diseño llamativo que abre el apetito, con el menú al frente y el contacto a un toque."),
    (">Burgers<", ">Hamburguesas<"),
    ("A bold site for a SoCal burger institution — full menu, both locations (Carson & Wilmington), hours, and one-tap contact.",
     "Un sitio con carácter para una institución de hamburguesas del sur de California: menú completo, sus dos locales (Carson y Wilmington), horarios y contacto a un toque."),
    ("These are complete, working demo websites we built to show exactly what we can build for you. Each one is the kind of site we'd build for a real business like yours.",
     "Son páginas de demostración completas y funcionando, hechas para mostrarte exactamente lo que podemos crear para ti. Cada una es el tipo de página que haríamos para un negocio real como el tuyo."),
    ("These are", "Son páginas de"),
    ("demonstration sites", "demostración"),
    ("built by our studio to show the work — imagine your business name, your photos, and your menu in their place.",
     "hechas por nuestro estudio para mostrar el trabajo. Imagina en su lugar el nombre de tu negocio, tus fotos y tu menú."),
    # pricing
    ("Every business is different — so is every quote.", "Cada negocio es diferente — y cada cotización también."),
    ("See a free demo of your business first. Then we send you a custom quote — you know the full cost before we start, with no obligation.",
     "Primero ve una demo gratis de tu negocio. Luego te enviamos una cotización a tu medida: sabes el costo total antes de empezar, sin compromiso."),
    ("Complete website + Google presence", "Página web completa + presencia en Google"),
    ("Priced for your business · 50% to start, 50% on delivery", "Precio según tu negocio · 50% para empezar, 50% en la entrega"),
    ("Complete mobile-friendly website with your photos, menu & services",
     "Página web completa que funciona en el celular, con tus fotos, menú y servicios"),
    ("Google Business Profile — appear on Maps & Search", "Perfil de Negocio de Google: aparece en Maps y en la Búsqueda"),
    ("Search Console, sitemap & indexing set up for you", "Search Console, mapa del sitio e indexación configurados por nosotros"),
    ("Contact button of your choice: call, WhatsApp, Telegram…", "Botón de contacto a tu elección: llamada, WhatsApp, Telegram…"),
    ("Account created in YOUR business's name — email & password handed to you at delivery",
     "Cuenta creada a nombre de TU negocio: te entregamos el correo y la contraseña"),
    ("Live in at most 5 business days", "Lista en máximo 5 días hábiles"),
    ("Maintenance & updates", "Mantenimiento y cambios"),
    ("We keep your site and Google profile current — new hours, prices, photos, seasonal updates. Just message us and it's done. Priced in your quote, and it starts the day your site goes live.",
     "Mantenemos al día tu página y tu perfil de Google: nuevo horario, precios, fotos, cambios de temporada. Solo mándanos un mensaje y queda listo. El precio va en tu cotización y empieza el día que tu página sale en línea."),
    ("Optional — cancel anytime, you keep everything", "Opcional: cancela cuando quieras y te quedas con todo."),
    ("Get your free quote", "Pide tu cotización gratis"),
    ("Tell us a little about your business and we'll reply with your custom quote — usually within one business day. Your demo is free and there's no obligation.", "Cuéntanos un poco de tu negocio y te respondemos con tu cotización, normalmente en un día hábil. Tu demo es gratis y sin compromiso."),
    ("50% / 50% payments", "Pagos 50% / 50%."),
    ("Half to start, half when your finished site is delivered — agreed in your quote first.", "Mitad para empezar y mitad cuando te entregamos la página terminada, acordado antes en tu cotización."),
    ("5 business days, max", "Máximo 5 días hábiles."),
    ("Your site is live within five business days of starting.", "Tu página queda en línea dentro de cinco días hábiles desde que empezamos."),
    ("Bank transfer or check", "Transferencia bancaria o cheque."),
    ("Simple payment — including a physical check if you prefer.", "Pago sencillo, incluso con cheque físico si lo prefieres."),
    ("Your account, your site, your Google profile. No lock-in.", "Tu cuenta, tu página, tu perfil de Google. Sin amarres."),
    # FAQ
    ("Questions every owner asks us", "Lo que todos los dueños nos preguntan"),
    ("How much does it cost, in total?", "¿Cuánto cuesta en total?"),
    ("Every business is different, so each project is quoted individually. Here's how it works: we build you a free demo first, then send you a custom quote — you see the full cost before we start, and there's no obligation to accept it. If you want us to keep everything updated, maintenance is an optional add-on, also priced in your quote. No hourly billing and no surprise fees.",
     "Cada negocio es diferente, así que cada proyecto se cotiza por separado. Así funciona: primero te hacemos una demo gratis y luego te enviamos una cotización a tu medida: ves el costo completo antes de empezar y no hay obligación de aceptarla. Si quieres que mantengamos todo al día, el mantenimiento es un extra opcional, también incluido en tu cotización. Sin cobro por hora y sin cargos sorpresa."),
    ("How long until my site is live?", "¿Cuánto tarda en estar lista mi página?"),
    ("At most 5 business days from the day we start. Most of that time is us building — all we need from you at the beginning is a short conversation and your photos, menu, or service list.",
     "Máximo 5 días hábiles desde el día que empezamos. Casi todo ese tiempo somos nosotros trabajando; al principio solo necesitamos una conversación corta y tus fotos, tu menú o tu lista de servicios."),
    ("Who owns the website and the Google account?", "¿De quién es la página web y la cuenta de Google?"),
    ("You do — completely. Everything is created in an account under your business's name, and at delivery we hand you the email and password. The website, the Google Business Profile, all of it is your property.",
     "Tuya, completamente. Todo se crea en una cuenta a nombre de tu negocio y, al entregarla, te damos el correo y la contraseña. La página, el Perfil de Negocio de Google, todo es de tu propiedad."),
    ("What happens if I stop the maintenance?", "¿Qué pasa si detengo el mantenimiento?"),
    ("You keep everything: your website stays live and your Google profile stays yours. You simply stop receiving our updates — and you can still update the site yourself with your access and the short guide we gave you. You can also restart maintenance later.",
     "Te quedas con todo: tu página sigue en línea y tu perfil de Google sigue siendo tuyo. Simplemente dejamos de hacer los cambios, y tú puedes seguir actualizando la página con tu acceso y la guía corta que te dimos. También puedes volver a contratar el mantenimiento después."),
    ("Do I need to meet you in person or visit an office?", "¿Tengo que reunirme con ustedes o ir a una oficina?"),
    ("No. We're a 100% online studio based in South Lake Tahoe, CA. Everything — the first conversation, the build, delivery, and updates — happens by message or email, wherever you are.",
     "No. Somos un estudio 100% en línea con base en South Lake Tahoe, CA. Todo (la primera conversación, el trabajo, la entrega y los cambios) se hace por mensaje o correo, estés donde estés."),
    ("How do customers contact me from the website?", "¿Cómo me contactan mis clientes desde la página?"),
    ("However you prefer. We set up a contact button of your choice — phone call, WhatsApp, Telegram, Messenger, or email — so customers reach you the way that works best for your business.",
     "Como tú prefieras. Ponemos un botón de contacto a tu elección (llamada, WhatsApp, Telegram, Messenger o correo) para que tus clientes te contacten de la forma que mejor le funcione a tu negocio."),
    ("How do I pay?", "¿Cómo pago?"),
    ("By bank transfer or check — whichever you prefer. It's 50% to start and the remaining 50% when your finished site is delivered. Just",
     "Por transferencia bancaria o con cheque, como prefieras. Es el 50% para empezar y el otro 50% cuando te entregamos tu página terminada. Solo"),
    ("email us to get started", "escríbenos por correo para empezar"),
    # closing
    ("Your next customer is searching right now.", "Tu próximo cliente te está buscando ahora mismo."),
    ("Let's make sure they find you. Send us a message about your business and we'll reply with the next steps — no pressure, no obligation.",
     "Asegurémonos de que te encuentre. Mándanos un mensaje sobre tu negocio y te contestamos con los siguientes pasos. Sin presión, sin compromiso."),
    ("Email us about your business", "Escríbenos sobre tu negocio"),
    ("Find us on Facebook", "Búscanos en Facebook"),
    ("Copy email address", "Copiar correo"),
    # form section
    ("Tell us about your business and we’ll build a free demo website for you — no commitment. We reply by email within 1 business day.",
     "Cuéntanos de tu negocio y te construimos una página de demostración gratis, sin compromiso. Te respondemos por correo en máximo 1 día hábil."),
    ("Loading…", "Cargando…"),
    ("Watch the video", "Mira el video"),
    # footer
    ("NorWeb Studio · South Lake Tahoe, California · A fully online studio — everything is done remotely, by message or email. Websites & Google presence for small businesses — free demos and custom quotes.",
     "NorWeb Studio · South Lake Tahoe, California · Un estudio 100% en línea: todo se hace a distancia, por mensaje o correo. Páginas web y presencia en Google para pequeños negocios — demos gratis y cotizaciones a tu medida."),
    # calculator JS + aria
    ('aria-label="Open menu"', 'aria-label="Abrir menú"'),
    ('aria-label="Main"', 'aria-label="Principal"'),    ("Optional", "Opcional"),
    ("Get my free demo & quote", "Quiero mi demo y cotización gratis"),
    ("DECEMBER SPECIAL", "ESPECIAL DE DICIEMBRE"),
    ("Restaurants: your digital menu is FREE this December", "Restaurantes: tu menú digital es GRATIS este diciembre"),
    ("All December, we're building free digital menus for restaurants, taquerías and cafés — your dishes, your prices, your colors, with a link and QR code for your tables. No catch and no obligation: it's our way of showing you what working with us is like.",
     "Todo diciembre estamos haciendo menús digitales gratis para restaurantes, taquerías y cafés: tus platillos, tus precios, tus colores, con enlace y código QR para tus mesas. Sin trampa y sin compromiso: es nuestra forma de mostrarte cómo trabajamos."),
    ("Claim my free menu", "Quiero mi menú gratis"),
    ("Offer ends December 31, 2026 · Restaurants in South Lake Tahoe, Stateline & the Los Angeles area",
     "La oferta termina el 31 de diciembre de 2026 · Restaurantes de South Lake Tahoe, Stateline y el área de Los Ángeles"),
]

def variants(s):
    yield s
    yield s.replace('&', '&amp;')
    yield s.replace("'", "’")
    yield s.replace("'", "’").replace('&', '&amp;')
    yield s.replace('"', '&quot;')
    yield s.replace('&', '&amp;').replace('"', '&quot;')

out = src
missed = []
for en, es in sorted(PAIRS, key=lambda p: -len(p[0])):
    done = False
    for v in variants(en):
        if v in out:
            # replacement must use the same escaping style as the matched variant
            r = es
            if '&amp;' in v and '&' in es:
                r = r.replace('&', '&amp;')
            if '&quot;' in v:
                r = r.replace('"', '&quot;')
            out = out.replace(v, r)
            done = True
            break
    if not done:
        missed.append(en)

print("MISSED:", len(missed))
for m in missed:
    print("  -", m[:110])

# lang + hreflang + switcher
out = out.replace('<html lang="en">', '<html lang="es">', 1)
out = out.replace('</title>', '</title>\n  <link rel="alternate" hreflang="en" href="https://norwebstudio.com/" />\n  <link rel="alternate" hreflang="es" href="https://norwebstudio.com/es/" />', 1)
out = out.replace('<span class="nav-cta">',
                  '<a href="https://norwebstudio.com/" lang="en">English</a>\n      <span class="nav-cta">', 1)

# form section heading: first "Quiero mi demo gratis" after id="demo-form" -> "Pide tu demo gratis"
i = out.find('id="demo-form"')
if i > 0:
    j = out.find('Quiero mi demo gratis', i)
    if j > 0:
        out = out[:j] + 'Pide tu demo gratis' + out[j + len('Quiero mi demo gratis'):]

# mailto subject/body in Spanish
subj = urllib.parse.quote('Quiero una página web para mi negocio')
body = urllib.parse.quote('Hola NorWeb Studio,\n\nMi negocio es:\nQué vendemos / hacemos:\nLa mejor forma de contactarme es:\n')
out = out.replace(
    'mailto:norwebs9@gmail.com?subject=I%20want%20a%20website%20for%20my%20business&body=Hi%20NorWeb%20Studio%2C%0A%0AMy%20business%20is%3A%0AWhat%20we%20sell%20%2F%20do%3A%0AThe%20best%20way%20to%20reach%20me%20is%3A%0A',
    f'mailto:norwebs9@gmail.com?subject={subj}&body={body}')
out = out.replace(
    'mailto:norwebs9@gmail.com?subject=I%20want%20a%20website%20for%20my%20business',
    f'mailto:norwebs9@gmail.com?subject={subj}')

# ES form: swap the EN embed URL for the Spanish form's embed URL
en_form = 'https://docs.google.com/forms/d/e/1FAIpQLScRtpbgyEc6uEc8CtLl5-3PAwzNWKWEjljx4DWScUzXa6s0_w/viewform?embedded=true'
es_form = 'https://docs.google.com/forms/d/e/1FAIpQLSeUEZfF2EvKN7i8qEuVey4adMe4wKjIna0EWHyE2vOI8QJ5JQ/viewform?embedded=true'
assert en_form in out
out = out.replace(en_form, es_form)

# canonical + og:url point at the Spanish URL in the ES build
out = out.replace('<link rel="canonical" href="https://norwebstudio.com/" />',
                  '<link rel="canonical" href="https://norwebstudio.com/es/" />', 1)
out = out.replace('<meta property="og:url" content="https://norwebstudio.com/" />',
                  '<meta property="og:url" content="https://norwebstudio.com/es/" />', 1)

(BASE / 'es').mkdir(exist_ok=True)
(BASE / 'es' / 'index.html').write_text(out, encoding='utf-8')
print("WROTE es/index.html:", len(out), "bytes")
