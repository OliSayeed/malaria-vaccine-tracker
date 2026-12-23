"""Every piece of text the respondent sees in a data-request workbook, by language.

build_templates.py writes these; import_returned.py checks returned workbooks
against them. The French and Portuguese are first drafts, to be checked by a
fluent speaker before sending. Any change to wording here is a change to the
contract with returned workbooks: the importer will refuse a workbook whose
headings or questions don't match the language's current text, so don't edit
the text for a language once workbooks in it have gone out (add a new version
instead).

Portuguese follows European / African norms (Mozambique, Angola): "ficheiro",
"registo", "stock", "equipa", "congelação".

Vaccine names (R21, RTS,S) and the YYYY-MM month values in cells are data, not
text, and are the same in every language.
"""

# Which language each target country gets. Anything not listed gets English.
COUNTRY_LANG = {
    "Burkina Faso": "fr",
    "Côte d'Ivoire": "fr",
    "DRC": "fr",
    "Mali": "fr",
    "Mozambique": "pt",
    "Angola": "pt",
}

# Country names as shown in the workbook, where they differ from our internal
# names (data/*.json).
COUNTRY_DISPLAY = {
    "en": {},
    "fr": {"DRC": "République démocratique du Congo"},
    "pt": {"Mozambique": "Moçambique"},
}

STRINGS = {}

# --------------------------------------------------------------------- English
STRINGS["en"] = {
    "title": "Malaria vaccine programme data request",
    "blank_country": "(blank template)",
    "sheets": {
        "readme": "Read me",
        "about": "About",
        "monthly": "Monthly (national)",
        "context": "Context",
        "area": "By area (optional)",
    },
    "readme": [
        ("{title}", "title"),
        ("Country: {country}", None),
        ("", None),
        ("Thank you for helping 1Day Africa's malaria vaccine impact tracker. This workbook asks for "
         "figures that most immunisation programmes already record for routine reporting and stock "
         "management. Please fill in the yellow cells.", None),
        ("", None),
        ("Sheets to complete", "bold"),
        ("1. About: who completed the workbook, and how we may use the data.", None),
        ("2. Monthly (national): national totals for each month since the vaccine was introduced.", None),
        ("3. Context: short questions about how the programme runs.", None),
        ("4. By area (optional): the same figures for each region, province or state.", None),
        ("", None),
        ("Terms used", "bold"),
        ("Doses received: doses that arrived at the national vaccine store.", None),
        ("Doses given: doses given to children, counted separately for each dose in the schedule (dose 1, 2, 3 and 4).", None),
        ("Doses discarded: doses that were never given and had to be thrown away, for example because they expired, "
         "were damaged, or were left over in a vial that had been opened.", None),
        ("In stock: doses received but not yet given or discarded, wherever they are stored.", None),
        ("Area: the largest administrative unit below national level (called a region, province or state, "
         "depending on the country).", None),
        ("", None),
        ("Rules", "bold"),
        ("- Leave a cell blank if you do not know the figure. Enter 0 only if the true figure is zero.", None),
        ("- The grey column shows the doses that UNICEF shipment reports say were delivered or due to be delivered "
         "each month (0 means our records show no delivery that month). These are our estimates: please give your "
         "own figures in the column next to them, even where they agree.", None),
        ("- There is one row for each month from the first shipment we know of to {end}. Fill in every "
         "month for which you have complete figures, and leave later months blank.", None),
        ("- If your country has used both R21 and RTS,S, each vaccine has its own rows.", None),
        ("- If you have figures for months or a vaccine not listed (for example from an earlier pilot), please "
         "tell us in your email and we will send an extended workbook.", None),
        ("- Use the Notes column for anything unusual, such as a month when not all facilities reported.", None),
        ("- You are welcome to attach exports from your own systems as well, but please complete this workbook.", None),
        ("", None),
        ("Please do not rename sheets or change column headings: we read the workbook automatically.", "bold"),
    ],
    # Replaces the "one row for each month" rule in an extended workbook.
    "readme_extended": [
        ("- There is one row for each month up to {end}, including the earlier months or extra vaccine you told us "
         "about. Fill in every month for which you have complete figures, and leave later months blank.", None),
        ("- The grey column is blank in the rows we added for you, because our records do not cover them.", None),
    ],
    "monthly_cols": [
        "Month (YYYY-MM)",
        "Vaccine (R21 or RTS,S)",
        "Doses received: our estimate from UNICEF reports",
        "Doses received at national store: your records",
        "Doses given: dose 1",
        "Doses given: dose 2",
        "Doses given: dose 3",
        "Doses given: dose 4",
        "Doses discarded: expired",
        "Doses discarded: damaged before opening (heat, freezing, breakage)",
        "Doses discarded: left over in opened vials (if recorded)",
        "Notes",
    ],
    "area_cols": [
        "Area (region, province or state)",
        "Month (YYYY-MM)",
        "Vaccine (R21 or RTS,S)",
        "Doses delivered to this area",
        "Doses given: dose 1",
        "Doses given: dose 2",
        "Doses given: dose 3",
        "Doses given: dose 4",
        "Doses discarded: all reasons",
        "Notes",
    ],
    "about_head": ("Question", "Answer"),
    "context_head": ("#", "Question", "Answer"),
    "about_rows": [
        "Country",
        "Name of person completing this workbook",
        "Job title",
        "Email address",
        "Date completed (YYYY-MM-DD)",
        "Which systems or records did the figures come from? (For example DHIS2, an electronic stock system, or paper registers.)",
        "How may we publish this data?",
        "Has everyone who needs to approve sharing this data approved it? (Yes / No / No approval needed)",
        "Is there anything else we should know?",
    ],
    "context_questions": [
        "On what date was the malaria vaccine first given to children in routine immunisation in your country?",
        "Which areas give the malaria vaccine, and on what date did each start? You may attach a separate list instead.",
        "At what age in months is each dose scheduled to be given? If the schedule allows a range of ages for a dose, please give the range.",
        "Is the vaccine given all year round, or only in certain months (for example, before the rainy season)? If only in certain months, which months?",
        "How many children of eligible age live in the areas that give the vaccine? Please give the year and the source of this figure.",
        "How many doses are currently in stock (received but not yet given or discarded), and on what date was that counted?",
        "Does that stock figure include only the national store, or also regional and district stores and health facilities?",
        "Have large numbers of doses been lost at once (for example a batch expiring, or a fridge failure)? If so, roughly when and how many?",
        "In your view, what are the main reasons children miss later doses?",
        "Are any of the figures in this workbook likely to be incomplete or unreliable? For example, months when not all facilities reported.",
    ],
    "publish_choose": "Please choose one of these:",
    "publish_options": [
        "Publish, credited to our national immunisation programme",
        "Publish only as part of totals across several countries",
        "Do not publish: for the tracker team's internal use only",
    ],
    "err_number": ("Whole number", "Please enter a whole number of doses (0 or more), or leave blank if unknown."),
    "err_month": ("Month", "Please type the month as YYYY-MM, for example 2023-10."),
    "err_vaccine": ("Vaccine", "Please choose R21 or RTS,S."),
}

# ---------------------------------------------------------------------- French
STRINGS["fr"] = {
    "title": "Demande de données sur le programme de vaccination antipaludique",
    "blank_country": "(modèle vierge)",
    "sheets": {
        "readme": "Lisez-moi",
        "about": "À propos",
        "monthly": "Mensuel (national)",
        "context": "Contexte",
        "area": "Par zone (facultatif)",
    },
    "readme": [
        ("{title}", "title"),
        ("Pays : {country}", None),
        ("", None),
        ("Merci de contribuer à l'outil de suivi de l'impact du vaccin antipaludique de 1Day Africa. Ce classeur "
         "demande des chiffres que la plupart des programmes de vaccination enregistrent déjà pour les rapports de "
         "routine et la gestion des stocks. Veuillez remplir les cellules jaunes.", None),
        ("", None),
        ("Feuilles à remplir", "bold"),
        ("1. À propos : qui a rempli le classeur, et comment nous pouvons utiliser les données.", None),
        ("2. Mensuel (national) : les totaux nationaux pour chaque mois depuis l'introduction du vaccin.", None),
        ("3. Contexte : quelques questions courtes sur le fonctionnement du programme.", None),
        ("4. Par zone (facultatif) : les mêmes chiffres pour chaque région ou province.", None),
        ("", None),
        ("Termes utilisés", "bold"),
        ("Doses reçues : doses arrivées au dépôt national de vaccins.", None),
        ("Doses administrées : doses administrées aux enfants, comptées séparément pour chaque dose du calendrier "
         "(doses 1, 2, 3 et 4).", None),
        ("Doses jetées : doses qui n'ont jamais été administrées et ont dû être éliminées, par exemple parce "
         "qu'elles étaient périmées, endommagées, ou restantes dans un flacon déjà ouvert.", None),
        ("En stock : doses reçues mais pas encore administrées ni jetées, quel que soit leur lieu de stockage.", None),
        ("Zone : la plus grande division administrative en dessous du niveau national (appelée région ou "
         "province selon le pays).", None),
        ("", None),
        ("Règles", "bold"),
        ("- Laissez une cellule vide si vous ne connaissez pas le chiffre. N'inscrivez 0 que si le chiffre réel "
         "est zéro.", None),
        ("- La colonne grise indique les doses que les rapports d'expédition de l'UNICEF donnent comme livrées, ou "
         "dont la livraison était prévue, chaque mois (0 signifie que nos données ne montrent aucune livraison ce "
         "mois-là). Ce sont nos estimations : veuillez indiquer vos propres chiffres dans la colonne voisine, même "
         "lorsqu'ils concordent.", None),
        ("- Il y a une ligne pour chaque mois, de la première expédition que nous connaissons jusqu'à {end}. "
         "Remplissez chaque mois pour lequel vous disposez de chiffres complets, et laissez les mois suivants "
         "vides.", None),
        ("- Si votre pays a utilisé à la fois R21 et RTS,S, chaque vaccin a ses propres lignes.", None),
        ("- Si vous disposez de chiffres pour des mois ou un vaccin qui ne figurent pas ici (par exemple d'un projet "
         "pilote antérieur), veuillez nous le signaler dans votre courriel et nous vous enverrons un classeur "
         "complété.", None),
        ("- Utilisez la colonne Remarques pour tout ce qui sort de l'ordinaire, par exemple un mois où toutes les "
         "formations sanitaires n'ont pas transmis leur rapport.", None),
        ("- Vous pouvez aussi joindre des exportations de vos propres systèmes, mais veuillez remplir ce classeur.", None),
        ("", None),
        ("Veuillez ne pas renommer les feuilles ni modifier les en-têtes de colonnes : nous lisons le classeur "
         "automatiquement.", "bold"),
    ],
    "readme_extended": [
        ("- Il y a une ligne pour chaque mois jusqu'à {end}, y compris les mois antérieurs ou le vaccin "
         "supplémentaire que vous nous avez signalés. Remplissez chaque mois pour lequel vous disposez de chiffres "
         "complets, et laissez les mois suivants vides.", None),
        ("- La colonne grise est vide dans les lignes que nous avons ajoutées pour vous, car nos données ne les "
         "couvrent pas.", None),
    ],
    "monthly_cols": [
        "Mois (AAAA-MM)",
        "Vaccin (R21 ou RTS,S)",
        "Doses reçues : notre estimation d'après les rapports de l'UNICEF",
        "Doses reçues au dépôt national : vos données",
        "Doses administrées : dose 1",
        "Doses administrées : dose 2",
        "Doses administrées : dose 3",
        "Doses administrées : dose 4",
        "Doses jetées : périmées",
        "Doses jetées : endommagées avant ouverture (chaleur, congélation, casse)",
        "Doses jetées : restantes dans des flacons ouverts (si enregistrées)",
        "Remarques",
    ],
    "area_cols": [
        "Zone (région ou province)",
        "Mois (AAAA-MM)",
        "Vaccin (R21 ou RTS,S)",
        "Doses livrées à cette zone",
        "Doses administrées : dose 1",
        "Doses administrées : dose 2",
        "Doses administrées : dose 3",
        "Doses administrées : dose 4",
        "Doses jetées : toutes raisons",
        "Remarques",
    ],
    "about_head": ("Question", "Réponse"),
    "context_head": ("N°", "Question", "Réponse"),
    "about_rows": [
        "Pays",
        "Nom de la personne qui remplit ce classeur",
        "Fonction",
        "Adresse électronique",
        "Date de remplissage (AAAA-MM-JJ)",
        "De quels systèmes ou registres proviennent les chiffres ? (Par exemple DHIS2, un système électronique de "
        "gestion des stocks, ou des registres papier.)",
        "Comment pouvons-nous publier ces données ?",
        "Toutes les personnes qui doivent approuver le partage de ces données l'ont-elles approuvé ? "
        "(Oui / Non / Aucune approbation nécessaire)",
        "Y a-t-il autre chose que nous devrions savoir ?",
    ],
    "context_questions": [
        "À quelle date le vaccin antipaludique a-t-il été administré pour la première fois à des enfants dans le "
        "cadre de la vaccination de routine dans votre pays ?",
        "Quelles zones administrent le vaccin antipaludique, et à quelle date chacune a-t-elle commencé ? Vous "
        "pouvez aussi joindre une liste séparée.",
        "À quel âge (en mois) chaque dose doit-elle être administrée selon le calendrier ? Si le calendrier permet "
        "une tranche d'âge pour une dose, veuillez indiquer cette tranche.",
        "Le vaccin est-il administré toute l'année, ou seulement certains mois (par exemple avant la saison des "
        "pluies) ? Si seulement certains mois, lesquels ?",
        "Combien d'enfants d'âge éligible vivent dans les zones qui administrent le vaccin ? Veuillez indiquer "
        "l'année et la source de ce chiffre.",
        "Combien de doses sont actuellement en stock (reçues mais pas encore administrées ni jetées), et à quelle "
        "date ce chiffre a-t-il été établi ?",
        "Ce chiffre de stock comprend-il seulement le dépôt national, ou aussi les dépôts régionaux et de district "
        "et les formations sanitaires ?",
        "Un grand nombre de doses a-t-il été perdu en une seule fois (par exemple un lot périmé, ou une panne de "
        "réfrigérateur) ? Si oui, à peu près quand et combien ?",
        "Selon vous, quelles sont les principales raisons pour lesquelles des enfants manquent les doses suivantes ?",
        "Certains chiffres de ce classeur sont-ils susceptibles d'être incomplets ou peu fiables ? Par exemple, des "
        "mois où toutes les formations sanitaires n'ont pas transmis leur rapport.",
    ],
    "publish_choose": "Veuillez choisir l'une de ces options :",
    "publish_options": [
        "Publier, en citant notre programme national de vaccination",
        "Publier uniquement dans des totaux regroupant plusieurs pays",
        "Ne pas publier : pour l'usage interne de l'équipe du projet uniquement",
    ],
    "err_number": ("Nombre entier", "Veuillez saisir un nombre entier de doses (0 ou plus), ou laisser vide si "
                   "le chiffre est inconnu."),
    "err_month": ("Mois", "Veuillez saisir le mois au format AAAA-MM, par exemple 2023-10."),
    "err_vaccine": ("Vaccin", "Veuillez choisir R21 ou RTS,S."),
}

# ------------------------------------------------------------------ Portuguese
STRINGS["pt"] = {
    "title": "Pedido de dados sobre o programa de vacinação contra a malária",
    "blank_country": "(modelo em branco)",
    "sheets": {
        "readme": "Leia-me",
        "about": "Sobre",
        "monthly": "Mensal (nacional)",
        "context": "Contexto",
        "area": "Por área (opcional)",
    },
    "readme": [
        ("{title}", "title"),
        ("País: {country}", None),
        ("", None),
        ("Obrigado por ajudar o monitor do impacto da vacina contra a malária da 1Day Africa. Este ficheiro pede "
         "números que a maioria dos programas de vacinação já regista para os relatórios de rotina e a gestão de "
         "stocks. Por favor, preencha as células amarelas.", None),
        ("", None),
        ("Folhas a preencher", "bold"),
        ("1. Sobre: quem preencheu o ficheiro e como podemos usar os dados.", None),
        ("2. Mensal (nacional): totais nacionais para cada mês desde a introdução da vacina.", None),
        ("3. Contexto: perguntas curtas sobre o funcionamento do programa.", None),
        ("4. Por área (opcional): os mesmos números para cada província ou região.", None),
        ("", None),
        ("Termos usados", "bold"),
        ("Doses recebidas: doses que chegaram ao armazém nacional de vacinas.", None),
        ("Doses administradas: doses administradas às crianças, contadas separadamente para cada dose do "
         "calendário (doses 1, 2, 3 e 4).", None),
        ("Doses descartadas: doses que nunca foram administradas e tiveram de ser deitadas fora, por exemplo por "
         "terem expirado, estarem danificadas ou terem sobrado num frasco já aberto.", None),
        ("Em stock: doses recebidas mas ainda não administradas nem descartadas, onde quer que estejam "
         "armazenadas.", None),
        ("Área: a maior divisão administrativa abaixo do nível nacional (chamada província ou região, conforme o "
         "país).", None),
        ("", None),
        ("Regras", "bold"),
        ("- Deixe a célula em branco se não souber o número. Escreva 0 apenas se o número real for zero.", None),
        ("- A coluna cinzenta mostra as doses que os relatórios de envios da UNICEF indicam como entregues, ou com "
         "entrega prevista, em cada mês (0 significa que os nossos registos não mostram nenhuma entrega nesse mês). "
         "São estimativas nossas: por favor, indique os seus próprios números na coluna ao lado, mesmo quando "
         "coincidem.", None),
        ("- Há uma linha para cada mês, desde o primeiro envio de que temos conhecimento até {end}. Preencha "
         "todos os meses para os quais tem números completos e deixe os meses posteriores em branco.", None),
        ("- Se o seu país usou tanto a R21 como a RTS,S, cada vacina tem as suas próprias linhas.", None),
        ("- Se tiver números para meses ou para uma vacina que não constam aqui (por exemplo, de um projeto-piloto "
         "anterior), indique-o no seu e-mail e enviaremos um ficheiro alargado.", None),
        ("- Use a coluna Observações para qualquer situação invulgar, como um mês em que nem todas as unidades "
         "sanitárias enviaram relatório.", None),
        ("- Pode também anexar exportações dos seus próprios sistemas, mas por favor preencha este ficheiro.", None),
        ("", None),
        ("Por favor, não mude o nome das folhas nem altere os cabeçalhos das colunas: lemos o ficheiro "
         "automaticamente.", "bold"),
    ],
    "readme_extended": [
        ("- Há uma linha para cada mês até {end}, incluindo os meses anteriores ou a vacina adicional que nos "
         "indicou. Preencha todos os meses para os quais tem números completos e deixe os meses posteriores em "
         "branco.", None),
        ("- A coluna cinzenta está em branco nas linhas que acrescentámos para si, porque os nossos registos não as "
         "abrangem.", None),
    ],
    "monthly_cols": [
        "Mês (AAAA-MM)",
        "Vacina (R21 ou RTS,S)",
        "Doses recebidas: a nossa estimativa com base nos relatórios da UNICEF",
        "Doses recebidas no armazém nacional: os seus registos",
        "Doses administradas: dose 1",
        "Doses administradas: dose 2",
        "Doses administradas: dose 3",
        "Doses administradas: dose 4",
        "Doses descartadas: expiradas",
        "Doses descartadas: danificadas antes de abrir (calor, congelação, quebra)",
        "Doses descartadas: sobras em frascos abertos (se registadas)",
        "Observações",
    ],
    "area_cols": [
        "Área (província ou região)",
        "Mês (AAAA-MM)",
        "Vacina (R21 ou RTS,S)",
        "Doses entregues a esta área",
        "Doses administradas: dose 1",
        "Doses administradas: dose 2",
        "Doses administradas: dose 3",
        "Doses administradas: dose 4",
        "Doses descartadas: todos os motivos",
        "Observações",
    ],
    "about_head": ("Pergunta", "Resposta"),
    "context_head": ("N.º", "Pergunta", "Resposta"),
    "about_rows": [
        "País",
        "Nome da pessoa que preenche este ficheiro",
        "Cargo",
        "Endereço de e-mail",
        "Data de preenchimento (AAAA-MM-DD)",
        "De que sistemas ou registos vêm os números? (Por exemplo, DHIS2, um sistema eletrónico de gestão de "
        "stocks ou registos em papel.)",
        "Como podemos publicar estes dados?",
        "Todas as pessoas que têm de aprovar a partilha destes dados já a aprovaram? "
        "(Sim / Não / Não é necessária aprovação)",
        "Há mais alguma coisa que devamos saber?",
    ],
    "context_questions": [
        "Em que data foi a vacina contra a malária administrada pela primeira vez a crianças na vacinação de rotina "
        "no seu país?",
        "Que áreas administram a vacina contra a malária, e em que data começou cada uma? Em alternativa, pode "
        "anexar uma lista separada.",
        "Com que idade, em meses, está previsto administrar cada dose? Se o calendário permitir um intervalo de "
        "idades para uma dose, indique esse intervalo.",
        "A vacina é administrada durante todo o ano ou apenas em certos meses (por exemplo, antes da época das "
        "chuvas)? Se apenas em certos meses, quais?",
        "Quantas crianças em idade elegível vivem nas áreas que administram a vacina? Indique o ano e a fonte "
        "deste número.",
        "Quantas doses estão atualmente em stock (recebidas mas ainda não administradas nem descartadas), e em que "
        "data foi feita essa contagem?",
        "Esse número de stock inclui apenas o armazém nacional, ou também os armazéns provinciais e distritais e as "
        "unidades sanitárias?",
        "Perderam-se muitas doses de uma só vez (por exemplo, um lote que expirou ou a avaria de um frigorífico)? "
        "Se sim, aproximadamente quando e quantas?",
        "Na sua opinião, quais são as principais razões pelas quais as crianças falham as doses seguintes?",
        "Algum dos números deste ficheiro poderá estar incompleto ou ser pouco fiável? Por exemplo, meses em que "
        "nem todas as unidades sanitárias enviaram relatório.",
    ],
    "publish_choose": "Por favor, escolha uma destas opções:",
    "publish_options": [
        "Publicar, com crédito ao nosso programa nacional de vacinação",
        "Publicar apenas como parte de totais de vários países",
        "Não publicar: apenas para uso interno da equipa do monitor",
    ],
    "err_number": ("Número inteiro", "Introduza um número inteiro de doses (0 ou mais), ou deixe em branco se não "
                   "souber."),
    "err_month": ("Mês", "Escreva o mês no formato AAAA-MM, por exemplo 2023-10."),
    "err_vaccine": ("Vacina", "Escolha R21 ou RTS,S."),
}

LANGS = tuple(STRINGS)


def lang_for(country):
    return COUNTRY_LANG.get(country, "en") if country else "en"


def display_name(country, lang):
    return COUNTRY_DISPLAY[lang].get(country, country)


def internal_name(shown):
    """Map a country name as shown in any language back to our internal name."""
    for names in COUNTRY_DISPLAY.values():
        for internal, disp in names.items():
            if shown == disp:
                return internal
    return shown


def detect_lang(sheetnames):
    """The language whose sheet names a workbook has, or None."""
    for lang, s in STRINGS.items():
        if all(name in sheetnames for name in s["sheets"].values()):
            return lang
    return None


# Every language must have the same shape, or the importer would misread one.
_en = STRINGS["en"]
for _lang, _s in STRINGS.items():
    for _k, _v in _en.items():
        assert _k in _s, (_lang, _k)
        if isinstance(_v, (list, tuple)):
            assert len(_s[_k]) == len(_v), (_lang, _k)
