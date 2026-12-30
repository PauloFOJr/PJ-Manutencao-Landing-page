"""Gera as páginas de serviço e de cidade, o sitemap.xml e o llms.txt.
Edite os textos abaixo e rode na raiz do projeto:  python3 tools/gerar_paginas.py
Cabeçalho das páginas é daqui; rodapé, botão flutuante e aviso de cookies vêm do index.html."""
import json, re, datetime, html, os

BASE = "https://manutencao.paulojr.dev.br/"
NEG = BASE + "#negocio"
WA = "https://wa.me/5551989406950?text="
from urllib.parse import quote

reviews = [r for r in json.load(open("js/reviews.json", encoding="utf-8")) if r.get("texto")]
home = open("index.html", encoding="utf-8", newline="").read().replace("\r\n", "\n")
rodape = home[home.index('<footer class="rodape">'):home.index('<script src="js/script.js">')]
rodape = rodape.replace('src="assets/', 'src="/assets/').replace('href="privacidade.html"', 'href="/privacidade.html"')

# slug: (nome, título da aba, H1, descrição, filtro de avaliações, intro, itens, dicas, perguntas)
SERVICOS = {
 "eletricista": ("Elétrica", "Eletricista em Cachoeirinha e Porto Alegre | Paulo Jr",
  "Eletricista em Cachoeirinha, Porto Alegre e região",
  "Eletricista para tomadas, disjuntores, DR, DPS e quadro elétrico em Cachoeirinha, Porto Alegre e região. Orçamento grátis pelo WhatsApp.",
  "létrica",
  "Atendimento elétrico em casas, apartamentos, comércios e condomínios, do ponto de tomada à revisão do quadro. Você fala direto com quem vai fazer o serviço.",
  ["Tomadas e interruptores", "Disjuntores", "Instalação e troca de DR e DPS", "Revisão do quadro elétrico"],
  ["Teste o DR a cada 6 meses.", "Verifique o DPS a cada 5 anos."],
  [("Como peço um orçamento de elétrica?", "Mande uma foto do ponto ou do quadro pelo WhatsApp e conte o que está acontecendo. O orçamento é grátis."),
   ("Para que servem o DR e o DPS?", "O DR desliga o circuito quando há fuga de corrente e ajuda a evitar choques. O DPS protege os equipamentos contra surtos, como os causados por raios.")]),
 "encanador": ("Hidráulica", "Encanador em Cachoeirinha e Porto Alegre | Paulo Jr",
  "Encanador em Cachoeirinha, Porto Alegre e região",
  "Encanador para vazamentos, flexíveis, boias, caixa acoplada, ralos, filtros e chuveiros em Cachoeirinha, Porto Alegre e região.",
  "idráulica",
  "Reparos hidráulicos para residências, comércios e condomínios, daquele pingo que não para até a troca de peças da caixa acoplada.",
  ["Vazamentos", "Troca de flexíveis", "Boias de caixa d'água", "Caixa acoplada", "Ralos e filtros", "Chuveiros"],
  ["Troque os flexíveis de água a cada 5 anos.", "Troque o mecanismo da caixa acoplada a cada 5 anos.", "Chuveiro esquentando pouco pode ser sinal de resistência no fim."],
  [("Meu vaso fica correndo água. Vocês resolvem?", "Sim. Na maioria dos casos o problema está no mecanismo da caixa acoplada. Mande um vídeo pelo WhatsApp para o orçamento."),
   ("O que faço enquanto o vazamento não é consertado?", "Feche o registro do ponto ou o geral e evite deixar água perto de tomadas e aparelhos.")]),
 "reparos-e-montagem": ("Reparos e montagem", "Reparos e Montagem em Cachoeirinha e Porto Alegre | Paulo Jr",
  "Pequenos reparos e montagem em Cachoeirinha, Porto Alegre e região",
  "Fixação de espelhos, vedação de janelas, calhas e pequenos consertos em Cachoeirinha, Porto Alegre e região. Orçamento grátis.",
  "Diversos",
  "Aquela lista de pequenas pendências que vai acumulando: junte tudo em uma mensagem e receba um orçamento só.",
  ["Fixação de espelhos", "Vedação de janelas", "Calhas", "Pequenos consertos"],
  ["Calha entupida costuma aparecer como mancha no forro ou na parede.", "Vedação ressecada em janela deixa a água da chuva entrar."],
  [("Posso juntar vários reparos na mesma visita?", "Sim. Liste tudo na mensagem, de preferência com fotos, para o orçamento considerar o conjunto."),
   ("Atendem condomínios e lojas?", "Sim, o atendimento é residencial, comercial e para condomínios.")]),
 "pintura": ("Pintura", "Pintura e Impermeabilização em Porto Alegre e Região | Paulo Jr",
  "Pintura e impermeabilização em Cachoeirinha, Porto Alegre e região",
  "Pintura e impermeabilização contra umidade e mofo em Cachoeirinha, Porto Alegre e região metropolitana. Orçamento grátis pelo WhatsApp.",
  "intura",
  "Pintura e impermeabilização para proteger paredes contra umidade e mofo, em residências, comércios e condomínios.",
  ["Pintura de paredes", "Impermeabilização", "Tratamento de áreas com umidade e mofo"],
  ["Pintar por cima da umidade não resolve: primeiro é preciso achar de onde vem a água.", "Mancha que aumenta depois da chuva pede revisão de calha, telhado ou vedação."],
  [("Como é feito o orçamento de pintura?", "Mande fotos das paredes e as medidas aproximadas do ambiente pelo WhatsApp."),
   ("Resolve parede com mofo?", "Depende da origem da umidade. Ela é avaliada antes, para o mofo não voltar por cima da tinta nova.")]),
}

# slug: (cidade, como se diz "em", título, intro, perguntas)
CIDADES = {
 "cachoeirinha": ("Cachoeirinha", "Cachoeirinha é a base do Paulo Jr. Elétrica, hidráulica, reparos e pintura para casas, apartamentos, comércios e condomínios, falando direto com quem faz o serviço.",
   [("Onde fica o atendimento?", "A base é em Cachoeirinha e o serviço é feito no seu endereço. Não há loja para visitação.")]),
 "porto-alegre": ("Porto Alegre", "Manutenção em Porto Alegre para apartamentos, casas, comércios e condomínios. Boa parte das avaliações do Paulo Jr no Google é de clientes da capital.",
   [("Atende apartamento em condomínio?", "Sim. Vale conferir antes com o condomínio os horários permitidos para serviços e avisar na mensagem.")]),
 "canoas": ("Canoas", "Serviços de manutenção em Canoas, cidade vizinha da base em Cachoeirinha: elétrica, hidráulica, reparos e pintura para casas e comércios.",
   [("Dá para resolver elétrica e hidráulica juntas?", "Sim. Conte os dois problemas na mesma mensagem para combinar uma única visita.")]),
 "gravatai": ("Gravataí", "Manutenção residencial, comercial e de condomínios em Gravataí, ao lado de Cachoeirinha. Também vale para a revisão preventiva, antes que o problema apareça.",
   [("Vocês fazem manutenção preventiva?", "Sim. Dá para revisar quadro elétrico, flexíveis, caixa acoplada e vedações em uma mesma visita.")]),
 "esteio": ("Esteio", "Atendimento de manutenção em Esteio. O orçamento começa pelo WhatsApp: uma foto ou um vídeo do problema já ajuda a passar o valor.",
   [("Preciso de uma visita para saber o preço?", "Muitas vezes uma foto ou um vídeo bastam para o orçamento, que é grátis.")]),
 "sapucaia-do-sul": ("Sapucaia do Sul", "Elétrica, hidráulica, reparos e pintura em Sapucaia do Sul, para casas, comércios e condomínios, com horário combinado.",
   [("Qual o horário de atendimento?", "De segunda a sexta, das 8h às 18h. Quando não tem outro jeito, dá para combinar sábado pela manhã.")]),
}

COMUNS = [("Quanto custa?", "O serviço começa em R$ 100,00. O orçamento é grátis, e se o problema não for resolvido, você não paga nada."),
          ("Tem garantia?", "Sim, a mão de obra tem garantia.")]
e = lambda s: html.escape(s, quote=False)

def cartao(r):
    n = int(r.get("estrelas", 5))
    onde = r.get("cargo") or r.get("detalhe", "")
    return (f'<li class="depoimento"><div class="depoimento__estrelas" role="img" aria-label="{n} de 5 estrelas">{"★"*n}</div>'
            f'<blockquote>“{e(r["texto"])}”</blockquote><p class="depoimento__autor"><strong>{e(r["nome"])}</strong><br>{e(onde)}</p></li>')

def depoimentos(filtro, titulo):
    sel = [r for r in reviews if filtro in (r.get("cargo") or r.get("detalhe", ""))][:4]
    if not sel: return ""
    return f'<section class="secao"><h2>{titulo}</h2><ul class="depoimentos" tabindex="0" aria-label="{titulo}">{"".join(map(cartao, sel))}</ul></section>'

def links(itens, atual=""):
    return '<ul class="elos">' + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in itens if s != atual) + "</ul>"

lista_serv = [(s, v[0]) for s, v in SERVICOS.items()]
lista_cid = [(s, v[0]) for s, v in CIDADES.items()]

def pagina(slug, titulo, desc, h1, intro, msg, corpo, perguntas, servico_ld):
    url = BASE + slug + "/"
    ld = {"@context": "https://schema.org", "@graph": [
        dict(servico_ld, **{"@type": "Service", "@id": url + "#servico", "url": url, "provider": {"@type": "HomeAndConstructionBusiness", "@id": NEG, "name": "Paulo Jr Manutenção e Serviços", "telephone": "+55-51-98940-6950", "url": BASE}}),
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": servico_ld["name"], "item": url}]}]}
    zap = WA + quote(msg)
    botao = lambda cls, txt: f'<a class="{cls}" data-whatsapp data-mensagem="{html.escape(msg)}" target="_blank" rel="noopener" href="{zap}">{txt}</a>'
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in perguntas + COMUNS)
    doc = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(titulo)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="theme-color" content="#2b506e">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(titulo)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE}assets/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/assets/logo.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Michroma&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/style.css">
  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
  </script>
</head>
<body>
  <a class="pular" href="#inicio">Ir para o conteúdo</a>
  <header class="topo">
    <a href="/" class="topo__marca" aria-label="Paulo Jr Manutenção e Serviços"><img src="/assets/logo-128.webp" alt="" width="44" height="44"><span>Paulo Jr</span></a>
    <nav class="topo__nav" aria-label="Principal"><a href="/#servicos">Serviços</a><a href="/#cidades">Cidades</a><a href="/#depoimentos">Avaliações</a></nav>
    {botao("botao botao--pequeno", "WhatsApp")}
  </header>
  <main id="inicio" tabindex="-1">
    <section class="secao">
      <h1>{e(h1)}</h1>
      <p class="pagina__intro">{e(intro)}</p>
      {botao("botao", "Pedir orçamento no WhatsApp")}
    </section>
    {corpo}
    <section class="secao secao--faixa" id="perguntas"><h2>Perguntas frequentes</h2><div class="faq">{faq}</div></section>
  </main>
  {rodape}<script src="/js/script.js"></script>
</body>
</html>
'''
    os.makedirs(slug, exist_ok=True)
    open(f"{slug}/index.html", "w", encoding="utf-8").write(doc)

for slug, (nome, titulo, h1, desc, filtro, intro, itens, dicas, qs) in SERVICOS.items():
    ul = lambda x: '<ul class="itens">' + "".join(f"<li>{e(i)}</li>" for i in x) + "</ul>"
    corpo = (f'<section class="secao secao--faixa"><h2>O que está incluído</h2>{ul(itens)}<h2>Quando ficar de olho</h2>{ul(dicas)}</section>'
             + depoimentos(filtro, "O que dizem os clientes")
             + f'<section class="secao"><h2>Cidades atendidas</h2>{links(lista_cid)}<h2>Outros serviços</h2>{links(lista_serv, slug)}</section>')
    pagina(slug, titulo, desc, h1, intro, f"Olá, Paulo! Vi seu site e gostaria de um orçamento de {nome.lower()}.", corpo, qs,
           {"name": nome, "serviceType": nome, "areaServed": [{"@type": "City", "name": n} for _, n in lista_cid]})

for slug, (cidade, intro, qs) in CIDADES.items():
    cards = "".join(f'<li class="servico"><h3>{e(v[0])}</h3><p>{e(", ".join(v[6]))}.</p><a class="servico__link" href="/{s}/">Saiba mais sobre {e(v[0].lower())}</a></li>' for s, v in SERVICOS.items())
    corpo = (f'<section class="secao secao--faixa"><h2>Serviços em {cidade}</h2><ul class="servicos">{cards}</ul></section>'
             + depoimentos(cidade, f"Clientes de {cidade}")
             + f'<section class="secao"><h2>Outras cidades</h2>{links(lista_cid, slug)}</section>')
    pagina(slug, f"Eletricista, Encanador e Reparos em {cidade} | Paulo Jr",
           f"Elétrica, hidráulica, reparos e pintura em {cidade}. Casas, comércios e condomínios. Orçamento grátis pelo WhatsApp.",
           f"Manutenção, elétrica e hidráulica em {cidade}", intro,
           f"Olá, Paulo! Vi seu site, sou de {cidade} e gostaria de um orçamento.", corpo, qs,
           {"name": f"Manutenção em {cidade}", "areaServed": {"@type": "City", "name": cidade}})

hoje = datetime.date.today().isoformat()
urls = [""] + [s + "/" for s in list(SERVICOS) + list(CIDADES)]
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{hoje}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open("llms.txt", "w", encoding="utf-8").write(
    "# Paulo Jr Manutenção e Serviços\n\n> Elétrica, hidráulica, pequenos reparos e pintura para residências, comércios e condomínios em Cachoeirinha, Porto Alegre e região metropolitana (RS).\n\n"
    "- Atendimento: segunda a sexta, 8h às 18h\n- Serviço a partir de R$ 100,00; orçamento grátis\n- WhatsApp: +55 51 98940-6950\n\n## Serviços\n\n"
    + "".join(f"- [{v[0]}]({BASE}{s}/): {v[3]}\n" for s, v in SERVICOS.items())
    + "\n## Cidades\n\n" + "".join(f"- [{n}]({BASE}{s}/)\n" for s, n in lista_cid))
print("ok", len(urls), "urls;", {c: sum(c in (r.get("cargo") or r.get("detalhe", "")) for r in reviews) for _, c in lista_cid})
