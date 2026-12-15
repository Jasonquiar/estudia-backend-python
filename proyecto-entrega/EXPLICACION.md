# Cómo funciona Cata de Café

> Este documento cuenta el proyecto con palabras sencillas. Si buscas el detalle técnico, está en el [README](README.md), en [DESPLIEGUE.md](api/DESPLIEGUE.md) y en [DECISIONES.md](api/DECISIONES.md).

## Qué hice

Hice el sistema de reservas de un café de especialidad, el Café La Ladera. Una persona entra a la página, ve qué tazas quedan hoy, crea su cuenta y aparta hasta dos tazas o un cupo en la cata del sábado. La barista entra con su propia cuenta y ve todas las reservas del día.

Está publicado y cualquiera puede usarlo:

- **La página:** <https://cata-de-cafe.vercel.app>
- **La API, con su manual de prueba:** <https://cata-de-cafe-api.vercel.app/docs>

---

## Las tres piezas, como si fueran parte del café

| En el café | En el proyecto | Qué hace |
|---|---|---|
| **El tablero y el mostrador**, lo que ve el cliente | La página (carpeta `web/`) | Muestra la carta y los formularios. No decide nada ni guarda nada: todo se lo pregunta a la API |
| **La barista**, que sabe las reglas | La API (carpeta `api/`, en Python) | Recibe cada pedido, revisa si se puede y responde. Es la única que habla con la base de datos |
| **El cuaderno de reservas** | MongoDB Atlas | Guarda la carta, las cuentas y las reservas. Vive en internet, en mi proyecto Estud_IA |

La página y la API están separadas a propósito. Puedo cambiar el diseño de la página sin tocar las reglas, y cambiar las reglas sin tocar el diseño.

---

## Qué pasa cuando alguien reserva

Imagina que Laura quiere dos tazas de V60:

1. **Laura llena el formulario** en la página y pulsa *Reservar*.
2. **La página le pasa el pedido a la API**, junto con una especie de pulsera de identificación (el *token*) que recibió al iniciar sesión.
3. **La API revisa, en orden:**
   - ¿Trae pulsera? Si no, responde "no sé quién eres".
   - ¿El pedido está bien escrito? Por ejemplo, ¿el celular tiene 10 números y pide al menos una taza? Si no, le dice qué campo está mal.
   - ¿Cumple las reglas del café? ¿Ese celular ya tiene dos tazas hoy? ¿Quedan tazas de V60? Si no, explica por qué no.
4. **Si todo está bien, la API lo anota en el cuaderno** (Atlas) y descuenta las dos tazas de una sola vez, para que nadie más se las lleve en ese mismo instante.
5. **La página recibe la respuesta** y le muestra a Laura su reserva.

Si Laura intenta pedir una tercera taza, la API responde **"Máximo 2 tazas por persona al día"**. Esa es la regla principal del café.

---

## Cómo lo publiqué (y lo que se complicó)

**1 · El cuaderno en Atlas.** Ya tenía un proyecto en Atlas llamado Estud_IA, así que no creé otro. Usé el mismo cluster, creé un usuario solo para esta entrega y dejé que los datos vivieran en una base nueva, `cafe_entrega_dev`. Así no toco mis otras bases.

**2 · La dirección y la clave del cuaderno.** Para que la API encuentre la base necesita una dirección con usuario y clave (la *URI*). Esa dirección **no está escrita en el código**: la API la lee de una "variable de entorno". En mi computador está en un archivo `.env` que nunca se sube a GitHub, y en Vercel está en su pantalla de variables. Por eso el repositorio puede ser público sin mostrar ninguna clave.

**3 · La API en Vercel.** Vercel toma el código de GitHub y lo convierte en una dirección web. Le indiqué la rama (`proyecto-final`), la carpeta (`proyecto-entrega/api`) y cuatro variables: la dirección de Atlas, el nombre de la base, una clave para firmar las pulseras y la dirección de la página que tiene permiso de hablarle.

**4 · La página en Vercel.** Es un segundo proyecto de Vercel, con la carpeta `proyecto-entrega/web`.

Lo que se complicó, y lo que aprendí:

- **Vercel no encontraba mi carpeta.** Solo mostraba las carpetas de la rama principal del repositorio, y mi proyecto estaba en otra rama. Lo resolví cambiando la rama principal en GitHub.
- **La página cargaba, pero no podía usar la API.** Los navegadores, por seguridad, no dejan que una página le hable a otra dirección si esa otra no la autoriza (eso se llama *CORS*). Faltaba decirle a la API cuál era la dirección de mi página y **volver a publicarla**: guardar la variable no basta, la API solo la lee al arrancar.
- **La primera visita tarda un poco.** En el plan gratis, la API se "duerme" cuando nadie la usa y tarda uno o dos segundos en despertar.

---

## Las decisiones importantes, en palabras sencillas

**1 · La cata del sábado tiene sus propias reglas.** Una taza normal tiene un límite de dos por persona y gasta tazas de la carta. La cata tiene 8 cupos, uno por persona, y no gasta tazas. En vez de llenar el código de "si es cata haz esto, si no haz lo otro", hice una pequeña ficha de reglas por cada tipo de reserva. Si mañana el café agrega domicilios, se escribe una ficha nueva y no se toca lo demás. (En programación esto se llama el patrón *Strategy*.)

**2 · Una base de datos solo para la entrega.** El código del curso tiene un seguro: solo escribe en bases cuyo nombre termina en `_dev`. Lo respeté y usé `cafe_entrega_dev`, una base nueva, para que el botón de "llenar con datos de ejemplo" no borre nada que ya tuviera.

**3 · Página y API por separado.** Así se trabaja en la vida real, y me obligó a entender CORS: la API solo atiende a la página que yo autoricé.

**4 · Cualquiera puede crear una cuenta, pero siempre como cliente.** Si alguien intenta registrarse como barista, la API lo rechaza. La barista solo existe porque yo la creé.

---

## Lo que todavía no hace

- No cobra: no hay pagos.
- Todo es "hoy": las tazas no se reinician solas al día siguiente.
- Si dos personas piden el **último** cupo de la cata en el mismo milisegundo, podrían quedar 9 en vez de 8. Lo dejé anotado porque, en un café pequeño, es muy poco probable.
- No se puede recuperar una clave olvidada.

---

## Pruébalo tú

1. Abre <https://cata-de-cafe.vercel.app>.
2. Crea una cuenta y reserva dos tazas.
3. Intenta una tercera: verás el mensaje de la regla.
4. Baja hasta **Detrás de escena**: ahí aparece cada pregunta que la página le hizo a la API y lo que contestó.

Si prefieres probar la API sin la página, abre <https://cata-de-cafe-api.vercel.app/docs>, elige una ruta y pulsa **Try it out**.

---

## Palabras que aparecen en los otros documentos

| Palabra | En sencillo |
|---|---|
| **API** | La parte que recibe pedidos y responde. No tiene pantalla |
| **Endpoint o ruta** | Cada "ventanilla" de la API, por ejemplo `/preparations` para ver la carta |
| **Token (JWT)** | La pulsera que te dan al iniciar sesión. Dice quién eres y vence en 30 minutos |
| **Variable de entorno** | Un dato que se le da al programa desde afuera, como una clave, para no escribirlo en el código |
| **URI** | La dirección completa para llegar a la base de datos, con usuario y clave |
| **Deploy** | Publicar: convertir el código en una dirección web |
| **CORS** | La lista de páginas a las que la API les permite hablarle desde el navegador |
| **Códigos 200, 201, 401, 409…** | La respuesta corta de la API: 200 y 201 son "listo", 401 es "¿quién eres?", 409 es "no se puede por una regla", 422 es "el pedido está mal escrito" |
