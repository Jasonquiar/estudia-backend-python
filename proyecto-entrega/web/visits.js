// Visitas: lee la carpeta visitas/ del repositorio con la API pública de GitHub
// y pinta una tarjeta por cada archivo .json válido.
const VISITS_URL = "https://api.github.com/repos/maikoldiaz/cafe-la-ladera/contents/visitas";
const visitList = document.querySelector("#visit-list");
const visitNote = document.querySelector("#visit-note");

const createVisitCard = ({ alias, preparation, neighborhood, hour }) => {
  const card = document.createElement("article");
  card.className = "visit";

  const title = document.createElement("h3");
  title.textContent = alias;   // textContent, no innerHTML: lo que escribe otra persona nunca se interpreta como HTML

  const line = document.createElement("p");
  line.textContent = `${preparation} · ${neighborhood}`;
  card.append(title, line);

  if (hour !== "") {
    const when = document.createElement("p");
    when.textContent = `Llega a las ${hour}`;
    card.append(when);
  }
  return card;
};

const loadVisits = async () => {
  // Abierta con doble clic (file://) la API no responde: se avisa y se sigue.
  if (location.protocol === "file:") {
    visitNote.textContent = "Las visitas aparecen cuando la página está publicada.";
    return;
  }
  try {
    const response = await fetch(VISITS_URL);
    if (!response.ok) throw new Error(`GitHub respondió ${response.status}`);
    const files = (await response.json()).filter(isJsonFile);

    let shown = 0;
    for (const file of files) {
      // Cada archivo se trata por separado: si uno falla, las demás visitas se siguen mostrando.
      try {
        const fileResponse = await fetch(file.download_url);
        if (!fileResponse.ok) throw new Error(`GitHub respondió ${fileResponse.status}`);
        const visit = parseVisit(await fileResponse.text());
        if (visit === null) {
          // Un archivo mal escrito no rompe la página: se omite y queda el aviso en la consola.
          console.warn(`La visita ${file.name} no es un JSON válido y no se muestra.`);
          continue;
        }
        visitList.append(createVisitCard(visit));
        shown += 1;
      } catch (error) {
        console.warn(`No se pudo leer la visita ${file.name}: ${error.message}`);
      }
    }
    visitNote.textContent = shown === 0 ? "Todavía no hay visitas: sé la primera." : `${shown} ${shown === 1 ? "visita" : "visitas"} en el café.`;
  } catch (error) {
    visitNote.textContent = "Las visitas aparecen cuando la página está publicada y hay conexión.";
  }
};

loadVisits();
