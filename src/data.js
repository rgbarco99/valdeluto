// data.js — World layout, cast, clues and deductions. Distances are metres; origin is the centre of the front edge of each room.
"use strict";

const CAST = {
  vera: { name: "Vera", pitch: 1.12 }, reme: { name: "Reme", pitch: 0.86 }, lerma: { name: "Dr. Lerma", pitch: 0.7 }, eladio: { name: "Sargento Fuentes", pitch: 0.55 },
  celso: { name: "Padre Celso", pitch: 0.78 }, irene: { name: "Irene", pitch: 1.02 }, tomas: { name: "Tomás", pitch: 0.6 }, candela: { name: "Candela", pitch: 1.25 },
  anselmo: { name: "Don Anselmo", pitch: 0.62 }, mateo: { name: "¿?", pitch: 1.5 },
};

// Exits: [x, y, targetRoom, targetX, targetY, side, condition?, blockedNode?]
const ROOMS = {
  hall: { name: "Vestíbulo", music: "hall", step: "wood", lights: [[1.85, 6.4, 3.4], [-4.5, 6.0, 2.4], [4.2, 6.2, 1.8]],
    exits: [[-0.95, 6.35, "comedor", 0, 0.6, "n"], [-5.7, 3.4, "salon", 4.9, 3.0, "w"], [5.7, 3.4, "capilla", -3.7, 1.3, "e"], [0, 0.35, "jardin", 0, 11.3, "s"], [-5.0, 5.2, "pasillo", -5.9, 1.6, "n"]],
    spots: [["o.reloj", 0.75, 6.1, "Reloj"], ["o.telefono", 2.4, 6.1, "Teléfono"], ["o.placa", 3.25, 6.3, "Placa de la presa"], ["o.cuadro", 1.6, 6.2, "Retrato"]] },
  comedor: { name: "Comedor", music: "hall", step: "stone", lights: [[0, 2.4, 3.2], [0, 4.4, 3.2]],
    exits: [[0, 0.35, "hall", -0.95, 5.8, "s"], [5.2, 3.2, "cocina", -4.3, 1.6, "e"]], spots: [["o.mesa", 0, 1.3, "La mesa"], ["o.cuerpo", 0, 6.2, "La cabecera", "act==3"]] },
  salon: { name: "Salón", music: "hall", step: "wood", lights: [[1.0, 6.2, 4.2], [-4.9, 6.0, 2.2]],
    exits: [[5.2, 3.0, "hall", -5.0, 3.4, "e"]], spots: [["o.piano", -2.6, 2.4, "Piano"], ["o.chimenea", 1.0, 5.9, "Chimenea", "act>=1"]] },
  cocina: { name: "Cocina", music: "hall", step: "stone", lights: [[1.2, 3.3, 3.8], [-2.3, 5.4, 2.0]],
    exits: [[-4.7, 1.6, "comedor", 4.6, 3.2, "w"], [4.7, 2.6, "servicio", -3.0, 1.2, "e"], [3.3, 2.05, "banos", -5.0, 1.5, "s", "act==1 || act==2"]],
    spots: [["o.hatillo", 1.0, 2.3, "Hatillo", "act>=1"], ["o.caldo", -2.2, 5.3, "Caldo"], ["o.calendario", 1.75, 5.9, "Calendario", "act>=1 && !calendario_cruz", "flash"], ["o.lift.cocina", 4.2, 5.8, "Montacargas"]] },
  servicio: { name: "Cuarto de servicio", music: "hall", step: "wood", lights: [[-0.2, 4.7, 3.0]],
    exits: [[-3.5, 1.2, "cocina", 4.2, 2.6, "w"]], spots: [["o.costurero", -1.65, 2.8, "Caja de lata", "act>=1"], ["o.maleta", 2.2, 2.2, "Maleta", "act>=1"]] },
  capilla: { name: "Capilla", music: "celso", step: "stone", lights: [[0, 8.0, 4.4], [-2.5, 8.0, 1.8]],
    exits: [[-4.2, 1.3, "hall", 5.0, 3.4, "w"]], spots: [["o.confesionario", -3.4, 6.2, "Confesionario", "act>=1", "flash"], ["o.libromuertos", 2.2, 6.6, "Libro de difuntos", "act>=1"], ["o.misal", -0.9, 7.2, "Misal", "act>=1"], ["o.mateo2", 0.9, 7.2, "?", "act>=2 && !mateo2", "ghost"]] },
  pasillo: { name: "Primer piso", music: "hall", step: "wood", lights: [[-3.8, 3.8, 2.4], [-1.0, 3.8, 2.4], [1.8, 3.8, 2.4], [4.6, 3.8, 2.4]],
    exits: [[-6.95, 1.6, "hall", -4.6, 4.7, "w"], [-5.2, 3.6, "biblioteca", 4.8, 1.6, "n", "act>=1", "p.anselmo_no"], [-2.4, 3.6, "cuarto_vera", 3.2, 1.5, "n"], [0.4, 3.6, "cuarto_irene", -3.6, 1.4, "n", "act>=1"], [3.2, 3.6, "consulta", 3.8, 1.4, "n", "act>=1"], [6.0, 3.6, "despacho", -3.8, 1.4, "n", "despacho_abierto", "o.despacho.puerta"]],
    spots: [["o.mateo1", 5.0, 3.2, "?", "act>=1 && !mateo1", "ghost"], ["o.pisadas", 1.8, 2.7, "Suelo", "act>=1", "flash"]] },
  biblioteca: { name: "Biblioteca", music: "crimen", step: "wood", lights: [[-0.85, 4.4, 4.2], [3.5, 4.6, 2.6]],
    exits: [[5.2, 1.6, "pasillo", -5.2, 3.1, "e"]], spots: [["o.cuerpo", 0.3, 3.1, "Don Anselmo", "act==1"], ["o.butaca", 0.3, 3.1, "La butaca", "act>=2"], ["o.vaso", -0.85, 3.2, "Vaso", "act>=1 && !has('tonico')"], ["o.nota", -1.3, 4.0, "Papel", "act==1 && !has('nota')"], ["o.album", -4.2, 1.8, "Álbum", "act>=1"], ["o.estanteria", 3.0, 6.7, "Estantería", "act>=1 && !lift", "flash"], ["o.lift.arriba", 3.0, 6.7, "Montacargas", "lift"]] },
  consulta: { name: "Consulta del doctor", music: "lerma", step: "stone", lights: [[-0.3, 4.4, 3.8]],
    exits: [[4.2, 1.4, "pasillo", 3.2, 3.1, "e"]], spots: [["o.maletin", 0.95, 3.5, "Maletín"], ["o.cajon", -0.35, 3.5, "Cajón"], ["o.recetario", 0.3, 4.6, "Cuaderno de gotas"], ["o.escritura", 1.9, 5.8, "Títulos"]] },
  cuarto_vera: { name: "Mi cuarto", music: "hall", step: "wood", lights: [[3.4, 5.2, 2.8], [-0.5, 5.3, 2.2]],
    exits: [[3.7, 1.5, "pasillo", -2.4, 3.1, "e"]], spots: [["o.camara", 1.35, 4.3, "Mi cámara", "act>=1"], ["o.sobre", -0.75, 4.6, "Tocador"], ["o.revelar", -2.35, 4.7, "Cubetas de revelado"], ["o.bombillas", 2.5, 3.4, "Mi maleta", "act>=1 && !bombillas1"]] },
  cuarto_irene: { name: "Cuarto de Irene", music: "irene", step: "wood", lights: [[-3.7, 5.2, 2.8], [1.2, 5.2, 2.2]],
    exits: [[-3.95, 1.4, "pasillo", 0.4, 3.1, "w"]], spots: [["o.pagina", 1.85, 4.9, "Tocador"]] },
  despacho: { name: "Despacho", music: "anselmo", step: "wood", lights: [[0.4, 4.4, 3.6], [3.9, 3.8, 2.6]],
    exits: [[-4.2, 1.4, "pasillo", 6.0, 3.1, "w"]], spots: [["o.testamento", 0.55, 3.6, "Cajón", "!has('testamento')"], ["o.anonimo", -0.55, 3.6, "Carpeta", "!has('anonimo')"], ["o.firmas", 0.0, 4.9, "Secante", "", "flash"], ["o.libreta", 1.5, 4.4, "Libreta", "!has('libreta')"], ["o.bombillas2", -2.6, 3.4, "Caja de bombillas", "!bombillas2"], ["o.llavepresa", -3.0, 2.0, "Maqueta", "!llave_presa"], ["o.caja", 3.2, 5.2, "Caja fuerte"]] },
  banos: { name: "Baños termales", music: "agua", step: "stone", lights: [[-2.6, 8.4, 2.6], [0.4, 8.4, 2.6], [3.6, 8.4, 2.8], [-4.9, 7.2, 2.2]],
    exits: [[-5.6, 1.5, "cocina", 3.3, 2.7, "w"], [5.6, 2.0, "bodega", -4.0, 1.5, "e"]], spots: [["o.banera", 3.0, 4.5, "Bañera"], ["o.cubos", 2.2, 4.7, "Cubos"], ["o.lift.abajo", 1.9, 8.3, "Montacargas"], ["o.caldera", -4.0, 7.2, "Caldera"]] },
  bodega: { name: "Bodega", music: "agua", step: "stone", lights: [[-0.6, 5.9, 2.8], [-1.15, 1.2, 2.4]],
    exits: [[-4.4, 1.5, "banos", 5.0, 2.0, "w"]], spots: [["$preso", 2.2, 2.8, "Reja", "preso=='tomas' || preso=='candela' || preso=='irene'"]] },
  jardin: { name: "Jardín y cementerio", out: 1, music: "fuera", step: "gravel", lights: [[-1.6, 10.4, 3.4], [1.6, 10.4, 3.4]],
    exits: [[0, 11.9, "hall", 0, 1.0, "n"], [-9.6, 5.2, "embarcadero", 0, 0.8, "w"], [9.6, 5.2, "presa", -7.3, 2.6, "e"]],
    spots: [["o.hiedra", 5.0, 7.4, "Lápida", "act>=1"], ["o.tumbas", -5.4, 7.9, "Tumbas"], ["o.mateo3", 6.4, 7.0, "?", "act==3 && !mateo3 && !mateo3no", "ghost"]] },
  embarcadero: { name: "Embarcadero", out: 1, music: "tomas", step: "wood", lights: [[-1.5, 1.6, 3.4], [5.9, 3.6, 3.0]],
    exits: [[0, 0.3, "jardin", -8.8, 5.2, "s"]], spots: [["o.traje", 3.9, 2.9, "Traje de buzo"], ["o.lago", 0, 8.2, "El lago"]] },
  presa: { name: "La presa", out: 1, music: "fuera", step: "stone", lights: [[-3.4, 5.4, 3.4], [3.0, 1.4, 3.2], [6.6, 5.4, 3.2]],
    exits: [[-7.7, 2.6, "jardin", 8.8, 5.2, "w"]], spots: [["o.compuerta", 0, 4.5, "Compuertas"], ["o.capataz", 4.8, 5.4, "Fotografía", "act>=1"], ["o.parte", 6.2, 4.8, "Libro de la presa", "act>=2"]] },
  pueblo: { name: "Valdeluto, 1949", under: 1, music: "agua", step: "none", lights: [], exits: [[0, 0.35, "$sube", 0, 0, "s"]],
    spots: [["b.puerta", -2.8, 13.9, "La puerta"], ["b.pozo", 3.6, 6.3, "Pozo"], ["b.carro", -4.0, 5.6, "Carro"]] },
  templo: { name: "La iglesia", under: 1, music: "agua", step: "none", lights: [], exits: [[0, 0.35, "pueblo", -2.8, 13.0, "s"]],
    spots: [["b.aranazos", 1.4, 1.0, "La puerta, por dentro"], ["b.marcas", -3.9, 6.0, "La pared"], ["b.lata", 2.6, 4.2, "Bajo un banco"], ["b.bancos", 0, 5.6, "Los bancos"], ["b.soga", -3.2, 9.2, "La soga"], ["b.sacristia", 4.4, 10.0, "Sacristía"]] },
};

// Where everybody is in each act: [room, x, y, facing]
const WHERE = {
  0: { candela: ["hall", -1.9, 2.6, "d"], irene: ["salon", 2.4, 4.6, "l"], eladio: ["salon", -0.6, 2.4, "r"], lerma: ["comedor", 1.9, 1.6, "l"], reme: ["cocina", -0.6, 3.9, "d"], celso: ["capilla", 0.9, 1.4, "u"], tomas: ["embarcadero", 1.6, 3.2, "d"] },
  1: { candela: ["servicio", 0.9, 2.6, "l"], irene: ["cuarto_irene", 2.1, 3.6, "d"], eladio: ["hall", 2.4, 4.4, "d"], lerma: ["biblioteca", -1.7, 2.8, "r"], reme: ["cocina", -0.6, 3.9, "d"], celso: ["capilla", 0, 6.6, "u"], tomas: ["embarcadero", 1.6, 3.2, "d"] },
  2: { candela: ["comedor", -2.2, 2.2, "r"], irene: ["salon", 1.2, 5.1, "d"], eladio: ["hall", 0.4, 4.4, "d"], lerma: ["consulta", 1.8, 2.6, "l"], reme: ["cocina", -0.6, 3.9, "d"], celso: ["capilla", 0, 6.6, "u"], tomas: ["embarcadero", 1.6, 3.2, "d"] },
  3: { candela: ["salon", -1.6, 5.2, "r"], irene: ["despacho", 1.7, 2.4, "l"], eladio: ["pasillo", 1.2, 2.6, "d"], lerma: ["biblioteca", 1.9, 2.6, "l"], reme: ["capilla", 0, 6.6, "u"], celso: ["comedor", 1.9, 2.2, "l"], tomas: ["salon", 1.4, 5.1, "d"] },
};
const PRISON = [2.3, 4.4, "d"];

// Every clue: [name, what Vera writes]. Extra entries [condition, text] replace the note once she knows better.
const CLUES = {
  carta: ["La carta del encargo", "Me contrató una semana antes de morir. «No se preocupe por el difunto. Lo habrá.»"],
  foto: ["Media fotografía", "Un niño con una bufanda roja de la mano de alguien que falta. «Mateo y Bl—». Don Anselmo dijo que esta foto era mía.", ["k_yo", "Mateo. Y la mano que falta es la mía."]],
  agua: ["Agua en los pulmones", "Tiene los pulmones llenos de agua del lago. En la biblioteca no hay ni una gota."],
  lazo: ["El nudo de los zapatos", "Dos orejas iguales y una vuelta de más. No es el nudo que llevaba por la tarde.", ["k_reme", "El nudo de Reme. Lo calzó ella, de rodillas, como a un niño."], ["knows('calzo')", "Dos orejas iguales y una vuelta de más. El nudo de Reme."]],
  montacargas: ["El montacargas", "Un montacargas de la ropa, detrás de la estantería. La puerta estaba cerrada por dentro, pero la biblioteca tiene dos puertas.", ["lift_usado", "Detrás de la estantería. Une los baños del sótano con la biblioteca y pasa por la cocina."]],
  tonico: ["El vaso de tónico", "Lo preparó el doctor, lo subió Candela y se lo dio Irene. Huele a almendra y a hospital."],
  nota: ["La nota", "«No puedo más con los nueve. Perdón.» Su letra. Estaba debajo de una jarra con barro.", ["has('tira')", "«No puedo más con los nueve. Perdón.» Es un recorte. El resto de la carta acabó en la caldera."]],
  tira: ["Lo que no ardió", "«...por eso esta noche voy a decir quién hizo la llamada.» Letra de don Anselmo. Y un puño de camisa a medio quemar."],
  reloj: ["El reloj parado", "Lleno de agua. Se paró a las 22:41. La campana sonó a las 23:40."],
  cubos: ["Los cubos con barro", "Barro rojo del lago. Alguien llevó agua a cubos hasta una bañera que tiene grifo."],
  cena: ["La foto de la cena", "Tiras de una misma fotografía. Cada invitado guardó la suya.", ["cena_entera", "1-XI-49, las once y cinco. Un cura con un abrigo en el regazo, un guardia, un hombre de bigote, la cocinera y una silla vacía. Foto Salcedo."]],
  capataz: ["La foto de la cuadrilla", "Anselmo Quiroga, ingeniero; Julián Roca, capataz, y su cuadrilla. 1949. Uno lleva gafas y pipa, otro bigote negro. El del bigote es el muerto de la butaca.", ["k_julian", "El de la pipa es el ingeniero Quiroga. El del bigote, el muerto de la butaca, es Julián Roca, el capataz."]],
  firmas: ["Las firmas del secante", "«Anselmo Quiroga», veinte veces. Las primeras, torpes. Las últimas, perfectas.", ["irene_firma", "«Anselmo Quiroga», veinte veces. El papel tiene quince años, y la «Q» no es la del ingeniero."]],
  libreta: ["La libreta de la junta", "El dinero de las casas, 1949. Falta más de la mitad. «J. — 312.000. El otro — 312.000.»"],
  escritura: ["La escritura", "Un consultorio en la calle de Serrano, Madrid. Marzo de 1950, al contado: 312.000 pesetas. En la pared del doctor."],
  recetario: ["El cuaderno de gotas", "Celso, 30. Irene, 20. Fuentes, 15. «D. Anselmo: no quiere.» Y el 31 de octubre, frasco nuevo."],
  testamento: ["El testamento", "Todo, «a las familias de los ocho, y a la novena, si vive, que vive»."],
  anonimo: ["Los anónimos", "«Falta una niña.» Letras recortadas de una revista de teatro.", ["candela_confiesa", "«Falta una niña.» Los mandó Candela, para que la echaran."]],
  brasa: ["La carta de la chimenea", "«...si uno habla, caemos los cuatro. Tú el primero, que fuiste el del candado.» Sin firma. A medio quemar."],
  parte: ["El libro de la presa", "1-XI-49, 23:05. Orden de soltar el agua por teléfono. «Ya no queda nadie, querido amigo.» No era la voz del ingeniero."],
  bufanda: ["La bufanda de Candela", "Roja. Ella dice que se la hizo su madre cuando era niña. Huele a tienda.", ["k_actriz", "Roja y nueva. Parte del disfraz."]],
  labor: ["La labor de Reme", "Una bufanda roja a medio tejer desde 1949. «Para la niña.» El punto es muy raro: espigas al revés."],
  correa: ["La correa de mi cámara", "Mi padre la trenzó con lana roja vieja, cuando yo era pequeña. Espigas al revés."],
  nana: ["La nana de Reme", "Dice que es de aquí, que la cantaría alguna criada. Yo sé cómo sigue."],
  nudo: ["El nudo de Reme", "Dos orejas iguales y una vuelta de más. Así lo ata todo Reme. Y así me ato yo los zapatos."],
  nueve: ["Los nueve nombres", "Justa, Fermín, Hilario, Engracia, Socorro, Damián, Rosa. Y los dos pequeños: Mateo y Blanca."],
  recibo: ["El recibo", "Tres mil pesetas a «C. Montes, actriz», «a cuenta de la representación». Septiembre. En el cajón del doctor."],
  cloral: ["El frasco de cloral", "Para dormir. En el maletín del doctor. Etiqueta de anteayer, y faltan dos tercios."],
  panuelo: ["El pañuelo con café", "El café que me sirvió el doctor. Almendra y hospital.", ["has('tonico')", "El café que me sirvió el doctor. Huele igual que el tónico del muerto."]],
  cinta: ["La cinta de Julián Roca", "«Yo había puesto el golpe. Otro puso la llave. Otro, el candado. Otro hizo una llamada.» No dice nombres. Y salvó a una niña."],
  cadena: ["La cadena", "La iglesia hundida está cerrada por fuera. El candado lleva un número: 17."],
  aranazos: ["La puerta, por dentro", "No hice foto. No hace falta."],
  lata: ["La lata", "«Estamos los nueve. Los niños están tranquilos. Les hemos dicho que es un juego.»"],
  cuerpos: ["Los bancos", "Ocho. Sentados en orden. Al lado del niño hay un hueco."],
  anillo: ["El anillo", "«A. Q., 1944.» De un hombre con el cráneo hundido, en la sacristía. En el bolsillo llevaba una pipa."],
  recuerdo: ["Un recuerdo", "Una campana, una soga y un niño que me empuja hacia arriba: «Tú sube, que yo aguanto la cuerda»."],
  neg_reme: ["Negativo 1: Reme", "Los antebrazos arañados. De hace unas horas."],
  neg_lerma: ["Negativo 2: Lerma", "Lleva una camisa bordada: «A. Q.»"],
  neg_eladio: ["Negativo 3: Fuentes", "En su llavero de servicio falta la 17."],
  neg_celso: ["Negativo 4: Celso", "Mira a la cámara.", ["celso_ve", "Mira a la cámara. Ve bultos y luces desde hace quince años, y no se lo ha dicho a nadie."]],
  neg_irene: ["Negativo 5: Irene", "Esconde un frasco de gotas en el pañuelo.", ["irene_gotas", "Sus gotas. Le echaba tres en el tónico todas las noches. Hoy también."]],
  neg_tomas: ["Negativo 6: Tomás", "El martillo tiene manchas.", ["tomas_campana", "El martillo tiene verdín de campana."]],
  neg_candela: ["Negativo 7: Candela", "En la mejilla, debajo de los polvos, una marca pequeña. Una media luna. Yo llevo una igual debajo de la tirita.", ["k_actriz", "La media luna de la mejilla es pintada. Es la marca que tendría que llevar Blanca."], ["reme_marca", "Una media luna en la mejilla, tapada con polvos. Justo donde la cabra mordió a Blanca. Y yo llevo otra igual."]],
  lamina: ["La hoja de contactos", "Siete retratos. Hay ocho."],
};

// Deductions: id -> [title, text, valid pairs of clues, what else Vera must know before the pair means anything to her]
const DEDUCTIONS = {
  subido: ["No murió en la biblioteca", "Lo ahogaron en el sótano y lo subieron por el hueco de detrás de la estantería. La puerta cerrada no significa nada.", [["montacargas", "agua"], ["montacargas", "cubos"], ["montacargas", "reloj"], ["cubos", "agua"], ["cubos", "reloj"]], "has('montacargas') && (has('reloj') || has('cubos'))"],
  hora: ["Una hora de más", "Murió a las 22:41, no con la campana. Las coartadas de las doce menos veinte no le sirven a nadie. ¿Y las de las once menos veinte?", [["reloj", "agua"], ["reloj", "tonico"]], ""],
  falsa: ["No se despedía", "La nota y la tira de la caldera son la misma carta. Alguien recortó una frase y quemó el resto. Quien lo hizo sabía lo de la llamada.", [["nota", "tira"]], ""],
  sedado: ["Dormido", "En el vaso había cloral. Mucho más que unas gotas. Por eso no hay señales de pelea.", [["tonico", "cloral"], ["tonico", "panuelo"], ["cloral", "panuelo"], ["tonico", "recetario"], ["cloral", "recetario"]], "has('tonico') && (has('cloral') || has('panuelo'))"],
  forcejeo: ["Al final se despertó", "Se agarró a unos brazos. Los de Reme están arañados.", [["neg_reme", "agua"], ["neg_reme", "tonico"], ["neg_reme", "cloral"], ["neg_reme", "panuelo"]], "has('agua') && k_sedado"],
  camisa: ["La camisa del muerto", "Al doctor se le mojó la camisa. Quemó la suya y se puso una de don Anselmo.", [["neg_lerma", "tira"]], ""],
  impostor: ["De izquierda a derecha", "El de la butaca era Julián Roca, el capataz. El ingeniero Quiroga es el de la pipa. Quince años contestando a un nombre que no era suyo.", [["capataz", "anillo"], ["capataz", "firmas"], ["capataz", "cinta"], ["anillo", "cinta"], ["anillo", "firmas"], ["firmas", "cinta"]], "has('cinta') || (has('capataz') && (has('anillo') || irene_firma || pipa))"],
  reparto: ["El otro", "Trescientas doce mil en la libreta y trescientas doce mil en la pared. «El otro» se compró un consultorio en Serrano.", [["libreta", "escritura"]], ""],
  llamada: ["La silla vacía", "A la hora exacta de la llamada, en la cena faltaba uno. Y alguien le sujetaba el abrigo.", [["cena", "parte"]], "cena_entera"],
  superviviente: ["Ocho", "Todos dicen nueve. Uno de los nueve está vivo.", [["nueve", "testamento"], ["nueve", "cuerpos"], ["nueve", "cinta"], ["nueve", "anonimo"], ["cuerpos", "anonimo"], ["cuerpos", "testamento"], ["cuerpos", "lata"], ["lata", "testamento"], ["anonimo", "testamento"]], "has('testamento') || has('cuerpos') || has('cinta')"],
  actriz: ["La hija pródiga", "Candela Montes, actriz. El doctor le paga para que haga de Blanca, la hija de Reme.", [["recibo", "bufanda"], ["recibo", "anonimo"], ["recibo", "neg_candela"], ["recibo", "labor"], ["neg_candela", "labor"]], "has('recibo') && sabe_mellizos && (reme_cree || (has('neg_candela') && reme_marca))"],
  tejido: ["Espigas al revés", "La correa de mi cámara la tejió Reme. ¿De dónde sacó mi padre esa lana?", [["labor", "correa"]], ""],
  yo: ["La novena", "Reme tejió una bufanda roja para su hija, y esa lana cuelga de mi cámara desde que tengo memoria. La novena está viva. Blanca soy yo.", [["correa", "foto"], ["correa", "nueve"], ["correa", "recuerdo"], ["correa", "testamento"], ["correa", "cuerpos"], ["correa", "cinta"], ["correa", "lamina"], ["nana", "recuerdo"], ["nana", "foto"], ["nana", "nueve"], ["nana", "cinta"], ["foto", "recuerdo"], ["recuerdo", "nueve"], ["recuerdo", "testamento"], ["recuerdo", "cuerpos"], ["recuerdo", "cinta"], ["recuerdo", "labor"], ["neg_candela", "recuerdo"]], "k_super && (knows('tejido') || (has('recuerdo') && (has('nana') || foto_entera)))"],
  calzo: ["Los zapatos", "Al muerto le ató los zapatos Reme. Calzar a un muerto no es matarlo. Pero ella estaba allí.", [["lazo", "nudo"]], ""],
  mano: ["La mano", "Los brazos arañados y el nudo de los zapatos. A don Anselmo lo ahogó Reme.", [["neg_reme", "lazo"], ["neg_reme", "nudo"], ["neg_reme", "cubos"], ["neg_reme", "reloj"]], "act>=2 && k_como && has('lazo') && has('nudo')"],
  cerebro: ["El que no tocó a nadie", "Lerma lo preparó todo y dejó que fuera otra persona quien pusiera las manos.", [], ""],
  encierro: ["No se agarraron a ninguna pared", "Los cerraron por fuera, con un candado.", [["cadena", "nueve"], ["cadena", "parte"], ["cadena", "cinta"], ["cadena", "cuerpos"], ["cadena", "lata"], ["cadena", "aranazos"], ["cadena", "brasa"], ["cadena", "neg_eladio"]], ""],
};

// Vera's own questions. Each one opens when something makes her ask it, and each answer appears when something makes it thinkable.
// To settle one, the player picks an answer and the clue that proves it. `auto` settles it when somebody tells her outright.
// opts: [id, text, visible when]; proof: [clue, valid when]; told: [when, how she knows]
const DINNER = [["celso", "El padre Celso", "past_celso || act>=2"], ["eladio", "El sargento Fuentes", "past_eladio || act>=2"], ["lerma", "El doctor Lerma", "past_lerma || act>=2"], ["reme", "Reme", "past_reme || act>=2"], ["anselmo", "Don Anselmo", ""]];
const QUESTIONS = [
  ["Esta noche", [
    { id: "causa", q: "¿De qué ha muerto don Anselmo?", when: "act>=1", ok: "agua", proof: [["agua", ""]], auto: "lerma_admite", told: [["true", "Al final me lo ha reconocido el doctor."]],
      opts: [["corazon", "Del corazón, como dice el doctor", ""], ["vaso", "De algo que había en el vaso", "has('tonico')"], ["agua", "Ahogado", "has('agua')"]] },
    { id: "puerta", q: "La puerta estaba cerrada por dentro. ¿Cómo salió quien lo dejó ahí?", when: "act>=1 && q_causa", ok: "lift", proof: [["montacargas", ""]], auto: "knows('subido')", told: [], ded: "",
      opts: [["nadie", "No salió nadie: estaba solo", ""], ["ventana", "Por la ventana", ""], ["llave", "Con otra llave", "llave_maestra || llave_despacho"], ["lift", "Por el montacargas de la ropa", "has('montacargas')"]] },
    { id: "donde", q: "Se ahogó en agua del lago, y en la biblioteca no hay agua. ¿Dónde fue?", when: "act>=1 && q_causa", ok: "banera", proof: [["reloj", ""], ["cubos", ""]], auto: "knows('subido') || reme_confesion || reme_confiesa", told: [["reme_confesion || reme_confiesa", "Me lo ha dicho Reme."]],
      opts: [["butaca", "En la misma butaca, con la jarra", "visto_nota"], ["lago", "Fuera, en el lago", ""], ["banera", "En la bañera del sótano", "vio_banera"]] },
    { id: "hora", q: "¿A qué hora murió?", when: "act>=1 && (has('reloj') || irene_subio || celso_dos || q_donde)", ok: "2241", proof: [["reloj", ""]], auto: "knows('hora')", told: [], ded: "hora",
      opts: [["2230", "A las diez y media, nada más cenar", ""], ["2241", "A las once menos veinte", "has('reloj')"], ["2300", "Hacia las once", "irene_subio || hora_celso || celso_dos"], ["2340", "A las doce menos veinte, con la campana", ""]] },
    { id: "quieto", q: "Nadie se deja ahogar en una bañera. ¿Por qué no se defendió?", when: "act>=1 && q_donde", ok: "dormido", proof: [["tonico", ""], ["cloral", ""], ["panuelo", ""]], auto: "k_sedado", told: [["sabe_lerma_vaso", "Me lo ha dicho Reme."]], ded: "sedado",
      opts: [["quiso", "Porque quería morirse", "visto_nota"], ["bebido", "Porque había bebido en la cena", ""], ["atado", "Porque lo ataron", "has('lazo')"], ["dormido", "Porque lo habían dormido", "has('cloral') || has('panuelo') || has('recetario') || has('neg_irene')"]] },
    { id: "nota", q: "«No puedo más con los nueve. Perdón.» ¿Se estaba despidiendo?", when: "act>=1 && has('nota')", ok: "trozo", proof: [["tira", ""]], auto: "knows('falsa')", told: [], ded: "falsa",
      opts: [["si", "Sí. Es su letra", ""], ["copia", "No. Alguien ha imitado su letra", "has('firmas')"], ["trozo", "No. Es un trozo de otra carta", "has('tira')"]] }]],
  ["1949", [
    { id: "nueve", q: "¿Por qué no salieron los nueve?", when: "act>=1 && (tomas_maleta || frase_igual || libro_cena || la_oimos || carta_quemada)", ok: "encerrados", proof: [["cadena", ""], ["aranazos", ""], ["brasa", "has('neg_eladio') || eladio_brasa"]], auto: "k_encierro", told: [["has('cinta')", "Lo dice la cinta de don Anselmo."], ["celso_cuenta", "Se le ha escapado al padre Celso."], ["sabe_cadena", "Lo ha dicho el sargento."]],
      opts: [["quisieron", "No quisieron marcharse", ""], ["camino", "Se equivocaron de camino", "past_reme"], ["dormian", "Dormían, y nadie los avisó", ""], ["encerrados", "Los encerraron", "carta_quemada || la_oimos || has('cadena')"]] },
    { id: "candado", q: "¿Quién puso el candado?", when: "act>=1 && (carta_quemada || k_encierro)", ok: "eladio", proof: [["neg_eladio", "has('cadena')"], ["cadena", "has('neg_eladio')"], ["brasa", "eladio_brasa"]], auto: "k_cadena", told: [["true", "Me lo ha dicho él. El sargento."]], opts: DINNER },
    { id: "llave", q: "¿Quién dio la llave de la iglesia?", when: "act>=1 && k_encierro", ok: "celso", proof: [], oral: 1, auto: "sabe_llavecelso", told: [["true", "Me lo ha dicho él. El padre Celso."]], opts: DINNER },
    { id: "llamada", q: "¿Quién hizo la llamada?", when: "act>=1 && (has('tira') || sabe_llamada)", ok: "lerma", proof: [["cena", "cena_entera"], ["parte", "querido || cena_entera"]], auto: "k_orden", told: [["testigo_lerma", "Me lo ha dicho el padre Celso."], ["sabe_silla", "Me lo ha dicho Reme."], ["true", "Lo ha reconocido él mismo."]], ded: "llamada", opts: DINNER },
    { id: "otro", q: "¿Quién es «el otro» de la libreta?", when: "act>=1 && has('libreta')", ok: "lerma", proof: [["escritura", ""]], auto: "k_dinero", told: [["sabe_dinero", "No lo ha negado."]], ded: "reparto", opts: DINNER },
    { id: "butaca", q: "¿Quién era de verdad el hombre de la butaca?", when: "act>=1 && (has('firmas') || has('anillo') || pipa || eladio_ella || (manos_obrero && has('capataz')))", ok: "cap", proof: [["firmas", "irene_firma || pipa || has('anillo')"], ["anillo", ""], ["capataz", "irene_firma || pipa || has('anillo')"]], auto: "k_julian", told: [["has('cinta')", "Lo dice él mismo en la cinta."], ["true", "Está escrito debajo de la foto, en el cuarto de Irene."]], ded: "impostor",
      opts: [["ing", "Anselmo Quiroga, el ingeniero", ""], ["cap", "Julián Roca, el capataz", "has('capataz')"], ["fermin", "Fermín Arrieta, el campanero", "tomas_maleta && has('nueve')"], ["foto", "Salcedo, el retratista", "cena_entera"]] }]],
  ["Las personas", [
    { id: "zapatos", q: "¿Quién le ató los zapatos al muerto?", when: "act>=1 && has('lazo')", ok: "reme", proof: [["nudo", ""]], auto: "knows('calzo') || k_reme", told: [["reme_confesion || reme_confiesa", "Me lo ha dicho ella. Reme."]], ded: "calzo",
      opts: [["el", "Él mismo, antes de cenar", ""], ["tomas", "Tomás, que vive de hacer nudos", ""], ["candela", "Candela", "lerma_guion"], ["reme", "Reme", "has('nudo')"]] },
    { id: "candela", q: "¿Quién es Candela?", when: "act>=1 && (candela_copia || candela_miente || programa_teatro || candela_media || has('neg_candela') || has('recibo') || reme_grita)", ok: "actriz", proof: [["recibo", ""]], auto: "k_actriz", told: [["candela_confiesa", "Me lo ha dicho ella."]], ded: "actriz",
      opts: [["doncella", "Una doncella que contestó a un anuncio", ""], ["blanca", "Blanca, la hija de Reme", "sabe_mellizos && (reme_cree || reme_grita || has('neg_candela'))"], ["actriz", "Una actriz a la que pagan por un papel", "programa_teatro || candela_media || has('recibo')"]] },
    { id: "mano", q: "¿Quién lo ahogó?", when: "act>=2 && q_donde && q_causa", ok: "reme", proof: [["neg_reme", ""]], auto: "k_reme", told: [["reme_confesion || reme_confiesa", "Me lo ha dicho ella. Reme."], ["lerma_trato", "Se le ha escapado al doctor. O no se le ha escapado."]], ded: "mano",
      opts: [["el", "Él mismo", "visto_nota"], ["tomas", "Tomás", "tomas_abajo || traje_mojado || has('neg_tomas')"], ["irene", "Irene", "irene_subio || irene_venta || has('neg_irene')"], ["eladio", "El sargento Fuentes", "eladio_manos || eladio_brasa || carta_quemada"], ["lerma", "El doctor Lerma", "has('cloral') || has('neg_lerma') || has('panuelo')"], ["candela", "Candela", "vaso_pasillo || programa_teatro"], ["reme", "Reme", "knows('calzo') || q_zapatos || has('neg_reme') || reme_ausente"]] },
    { id: "cabeza", q: "No lo hizo una sola persona. ¿Quién lo preparó?", when: "act>=2 && (k_reme || celso_dos || knows('camisa') || k_sedado)", ok: "lerma", proof: [["recibo", ""], ["panuelo", ""], ["neg_lerma", "camisa_quemada"]], auto: "k_reme && (sabe_lerma_vaso || sabe_motivo_lerma || lerma_guion)", told: [["sabe_motivo_lerma", "Me lo ha dicho él. Con mucha calma."], ["sabe_lerma_vaso", "Reme me ha contado quién puso el vaso."], ["true", "Candela me ha contado quién escribió la frase."]], ded: "cerebro",
      opts: [["irene", "Irene, que hereda", "irene_venta || irene_gotas || has('neg_irene')"], ["eladio", "El sargento, que tenía miedo", "eladio_teme || carta_quemada"], ["celso", "El padre Celso, que se hace el ciego", "celso_ve || has('neg_celso')"], ["tomas", "Tomás, por su padre", "past_tomas"], ["lerma", "El doctor Lerma", "has('cloral') || has('recibo') || has('panuelo') || has('neg_lerma')"]] },
    { id: "blanca", q: "Uno de los nueve está vivo. ¿Quién?", when: "act>=1 && k_super", ok: "vera", proof: [["correa", "knows('tejido')"], ["recuerdo", ""], ["foto", "foto_entera"]], auto: "k_yo", told: [], ded: "yo",
      opts: [["nadie", "Nadie. Es una manera de hablar", ""], ["candela", "Candela", "reme_cree || has('neg_candela')"], ["irene", "Irene", "irene_duda_padre || irene_sabe"], ["vera", "Yo", "knows('tejido') || has('recuerdo') || foto_entera"]] }]],
];

// What the last page counts as found out: [id, , , visible, [[condition, text]], hint]
const FACTS = [
  ["pueblo", "", "", "true", [["true", "sí"]], ""],
  ["porque", "", "", "true", [["sabe_motivo49 || (k_encierro && k_julian && sabe_motivo49a)", "sí"]], ""],
  ["dinero", "", "", "true", [["k_dinero && k_julian", "sí"]], ""],
  ["cierre", "", "", "true", [["k_cadena && sabe_llavecelso", "sí"]], ""],
  ["orden", "", "", "true", [["k_orden", "sí"]], ""],
  ["julian", "", "", "true", [["k_julian", "sí"]], ""],
  ["superviviente", "", "", "true", [["k_yo", "sí"]], ""],
  ["hoy", "", "", "true", [["k_julian && (has('tira') || has('cinta'))", "sí"]], ""],
  ["cerrado", "", "", "true", [["k_como", "sí"]], ""],
  ["donde", "", "", "true", [["has('reloj') && (k_como || q_donde)", "sí"]], ""],
  ["dormido", "", "", "true", [["k_sedado", "sí"]], ""],
  ["mano", "", "", "true", [["k_reme", "sí"]], ""],
  ["candela", "", "", "true", [["k_actriz", "sí"]], ""],
  ["cabeza", "", "", "true", [["k_lerma", "sí"]], ""],
];

// "Quién es quién": one line now, then what each one says and what I have learnt
const WHO = {
  candela: ["La doncella. Llegó en septiembre.", [["candela_miente", "Dice que contestó a un anuncio."], ["candela_dice", "Dice que estaba en la cocina, con la bandeja."], ["has('neg_candela') && !k_actriz", "Se tapa con polvos una marca de la mejilla."], ["vaso_pasillo", "Subió el tónico y lo dejó diez minutos en el pasillo."], ["candela_media && !candela_confiesa", "Es actriz. Dice que la contrató don Anselmo."], ["k_actriz", "Es actriz. Lerma le paga para hacer de Blanca."]]],
  irene: ["Hija y heredera de don Anselmo.", [["past_irene", "En 1949 tenía siete años y estaba interna. Al volver, su padre «olía distinto»."], ["irene_venta", "Tiene un contrato de venta en el bolso. Él se negaba a firmar."], ["irene_subio", "Dice que a las 22:45 llamó a la biblioteca y nadie contestó."], ["has('neg_irene') && !irene_gotas", "Esconde un frasco de farmacia."], ["irene_gotas", "Le echaba tres gotas en el tónico todas las noches."], ["irene_sabe && k_julian", "Sabe desde hace seis meses que no era su padre."]]],
  eladio: ["Sargento de la Guardia Civil, retirado.", [["past_eladio", "En 1949 dirigió la evacuación. Después lo ascendieron."], ["eladio_firmo", "Firmó un atestado que no escribió."], ["eladio_dice", "Dice que a las once menos veinte fumaba en la puerta con el doctor."], ["eladio_manos", "A las once y pico se lavó las manos dos veces."], ["k_cadena", "Puso el candado de la iglesia."], ["lerma_tabaco", "Se desdice: el doctor no estuvo con él."], ["eladio_vigila", "Vigila al doctor."]]],
  lerma: ["Médico de la casa y viejo amigo de don Anselmo.", [["past_lerma", "Dice que aquella noche estaba cenando."], ["lerma_coartada", "Dice que estuvo con el sargento, fumando, y luego con Irene."], ["lerma_admite", "Me ha confesado que mintió con lo del corazón. Dice que fue un suicidio."], ["lerma_2315", "Entró en el salón a las once y cuarto."], ["has('neg_lerma')", "Lleva una camisa con las iniciales «A. Q.»."], ["k_dinero", "Se quedó con la mitad del dinero de las casas."], ["k_orden", "Hizo la llamada."], ["cafe_finge || cafe_bebido", "Me sirvió un café con algo dentro."], ["k_lerma", "Lo preparó todo."]]],
  celso: ["El cura. Dice que está ciego desde noviembre de 1949.", [["past_celso", "En 1949 era el párroco."], ["celso_dos", "Oyó subir el montacargas hacia las once. Dos respiraciones."], ["celso_ve", "Ve bultos y luces. No se lo ha dicho a nadie."], ["celso_vio", "Vio pasar a dos: una manta y una camisa blanca empapada."], ["sabe_llavecelso", "Dio la llave de la iglesia."]]],
  reme: ["El ama de llaves y cocinera.", [["sabe_mellizos", "Perdió a sus mellizos, Mateo y Blanca, en 1949."], ["reme_dice", "Dice que estaba sirviendo café en el salón."], ["hora_irene && reme_dice", "En el salón no hubo café."], ["(knows('calzo') || q_zapatos) && !k_reme", "Le ató los zapatos al muerto."], ["has('neg_reme') && !k_reme", "Tiene los antebrazos arañados."], ["reme_ausente", "Volvió del sótano a las once y veinte con el pelo mojado."], ["reme_cree && !k_actriz", "Trata a Candela como a una hija."], ["reme_cree && k_actriz", "Cree que Candela es su hija."], ["k_reme", "Ahogó a don Anselmo."], ["k_yo", "Es mi madre."]]],
  tomas: ["Buzo. Vive en el embarcadero.", [["past_tomas", "Su padre es uno de los nueve."], ["tomas_maleta", "Su padre tenía la maleta hecha."], ["tomas_abajo && !tomas_campana", "Dice que estaba «abajo del todo», con un encargo."], ["irene_tomas || irene_aliada", "Irene le paga para que busque algo en el pueblo hundido."], ["tomas_campana", "La campana de medianoche la tocó él, por encargo de don Anselmo."]]],
};

const ENDINGS = {
  NATURAL: ["El corazón", "Nadie dijo nada. Se os da muy bien."], OVEJA: ["El inocente", "Un nombre bastó."], SILLA: ["La décima silla", "Confiaste en quien no debías, o acusaste sin pruebas."],
  MANO: ["La mano", "Encontraste a la asesina. No encontraste al culpable."], SILENCIO: ["Lo que no se dice", "Una mentira más, por amor o por ignorancia."], AGUA: ["Agua por agua", "La cuerda se soltó."],
  VERDAD: ["Toda la verdad", "Dolió, y salió en el periódico."], FAMILIA: ["Retrato de familia", "Sacaste a los nueve a la luz."],
};

const FLOOD = { 2: { banos: 1, bodega: 0.55 }, 3: { banos: 1, bodega: 1, cocina: 0.5, comedor: 0.5, salon: 0.42, hall: 0.42, capilla: 0.42, servicio: 0.5 } };

// Consequences shown after the ending: [condition, text]
const EPILOGUE = [
  ["sobre_devuelto", "Devolviste el sobre. Don Anselmo murió sin saber si lo abrirías."], ["sobre_publico", "Abriste el sobre delante de todos, y Lerma supo quién eras antes que tú."], ["sobre_guardado && !sobre_publico", "Guardaste el secreto de un muerto hasta estar sola."],
  ["hora_sola", "Pasaste la última hora sola: viste a alguien con una manta y dos cubos, y te quedaste sin coartada."], ["hora_irene", "Pasaste la última hora junto al piano, dándole coartada a Irene."], ["hora_candela", "Pasaste la última hora con Candela y una carta que no era de su baraja."], ["hora_celso", "Pasaste la última hora en la capilla y oíste subir el montacargas."],
  ["enc_tomas", "Encerraste a Tomás en la bodega."], ["enc_candela", "Encerraste a Candela, y a Reme se le rompió la voz."], ["enc_irene", "Encerraste a Irene en su propia casa."], ["enc_nadie", "Convenciste al sargento de no encerrar a nadie."], ["enc_vera", "Te ofreciste tú. El agua te devolvió un recuerdo."],
  ["cafe_bebido", "Te bebiste el café del doctor y te drogó."], ["cafe_finge", "Fingiste beberte el café del doctor y te quedaste con el pañuelo."], ["eladio_vigila && candela_confiesa", "Le enseñaste el pañuelo al sargento, y eso salvó a Candela."], ["candela_oculta", "Escondiste a Candela en tu cuarto. Lerma llamó tres veces a la puerta."],
  ["!vive('candela')", "Candela murió en los baños. El doctor se quedó sin testigo."], ["!vive('tomas')", "Tomás murió como su padre, detrás de una puerta cerrada por fuera."], ["tomas_herido", "Cerraste los ojos y la bala alcanzó a Tomás."],
  ["reme_salvo", "Reme abrió la bodega a ciegas. Esta vez llegó a tiempo."], ["eladio_salvo", "El sargento bajó al agua con el capote puesto."],
  ["buceo", "Bajaste al pueblo hundido."], ["has('anillo')", "Encontraste al verdadero Anselmo Quiroga."], ["compuertas", "Abriste las compuertas. El lago se fue y el pueblo volvió."],
  ["reme_sabe", "Reme leyó la correa con los dedos y te llamó por tu nombre."], ["reme_actriz", "Le dijiste a Reme que Candela era un papel."], ["reme_doce", "Reme supo lo que significaba «espere a las doce»."], ["trato", "Hiciste un trato con el doctor."],
  ["tomas_ocho", "Tomás tocó ocho veces. Sonaron nueve."], ["has('lamina')", "Retrataste a los siete. En la hoja de contactos había ocho."], ["cena_entera", "Juntaste las cuatro tiras de la cena. Tu padre había hecho la foto."], ["irene_gotas", "Irene creyó toda la noche que lo había matado ella."], ["celso_ve", "Descubriste que el ciego veía."], ["mateo1 && mateo2 && mateo3", "Encontraste a Mateo las tres veces."],
];
// Hints about what was left unseen
const MISSED = [
  ["!mateo1 && !mateo2 && !mateo3", "Alguien pequeño te estuvo mirando toda la noche. Cuando el flash zumba, hay que hacerle caso."], ["(mateo1 || mateo2 || mateo3) && !(mateo1 && mateo2 && mateo3)", "El niño de la bufanda aparece tres veces: en un pasillo, en un altar y ante una lápida."],
  ["!has('lamina')", "Si retratas a los siete y los revelas, en la hoja de contactos hay una sorpresa."], ["!cena_entera", "Cuatro personas guardaron una tira de la misma fotografía."], ["!has('cinta')", "Don Anselmo dejó una cinta para ti en su despacho. La caja se abre con la hora en que dejó de sonar la campana."], ["!buceo", "Tomás tiene dos trajes de buzo."], ["buceo && !has('anillo')", "En la iglesia hundida hay una puerta que solo abre la llave del cura."], ["!compuertas", "Las compuertas de la presa todavía giran."],
  ["!has('correa')", "No miraste con atención tu propia cámara."], ["!candela_confiesa", "Candela sabe quién le escribió el texto."], ["!k_lerma", "Quien lo ahogó no lo planeó."],
];

// The whole story in order, for the last page: [facts that prove it, sentence, what is missing]
const TRUTH = [
  ["1949", [
    [["pueblo"], "Iban a inundar Valdeluto para llenar una presa. El Estado pagó a las familias por sus casas.", "Qué hay debajo del lago."],
    [["dinero"], "Julián Roca, el capataz, y el doctor Lerma se quedaron con más de la mitad: 312.000 pesetas cada uno.", "Qué fue del dinero de las casas."],
    [["porque"], "El ingeniero Quiroga lo descubrió. La noche del 1 de noviembre Julián lo mató de un golpe en la sacristía. Nueve vecinos velaban en los bancos y lo vieron.", "Por qué encerraron a los nueve."],
    [["cierre"], "Celso dio una llave. Eladio puso un candado. «Que no salgan hasta mañana.» Ninguno de los dos preguntó más.", "Quién cerró la iglesia."],
    [["orden"], "A las once y cinco, a mitad de la cena, Lerma se levantó, llamó a la presa con la voz de otro y volvió a terminarse el plato. Solo él supo lo del agua hasta que sonó la campana. Entonces lo supieron todos, y nadie se levantó.", "Quién soltó el agua."],
    [["superviviente"], "A las tres, cuando la campana paró, Julián cogió una barca. En el hueco del campanario había un niño empujando a su hermana. Le llegó el brazo para uno. A Blanca se la llevó Salcedo, el retratista que había fotografiado la cena, y la llamó Vera.", "Qué fue de Blanca."],
    [["julian"], "Julián se quedó con el nombre del ingeniero, con su silla y con su hija, Irene.", "Quién era el hombre de la butaca."],
  ]],
  ["Esta noche", [
    [["hoy"], "Quince años después, Julián quiso decirlo en voz alta: también lo que solo sabía él, quién hizo la llamada. Por eso hizo venir a Vera.", "Por qué esta noche."],
    [["cabeza"], "Lerma lo supo por una carta que Julián les escribió a todos. Recortó de ella una frase de despedida, quemó el resto y se puso a preparar un vaso.", "Quién lo preparó."],
    [["candela"], "En septiembre ya había contratado a una actriz, Candela, para que fuera Blanca y le dijera a Reme una sola frase: «Era don Anselmo».", "Quién es Candela."],
    [["dormido"], "En el tónico echó cloral para dormir a un caballo. Irene, sin saberlo, le puso tres gotas más.", "Por qué casi no se defendió."],
    [["mano"], "Reme lo ahogó con agua del lago, le ató los zapatos como a un niño y, más tarde, lo sentó a cenar con los nueve.", "Quién lo ahogó."],
    [["donde"], "Fue en la bañera del sótano, a las 22:41.", "Dónde y a qué hora murió."],
    [["cerrado"], "Lo subieron entre dos por el montacargas. A Lerma se le empapó la camisa: quemó la suya y se puso una del muerto.", "Cómo entró en una habitación cerrada."],
  ]],
];
