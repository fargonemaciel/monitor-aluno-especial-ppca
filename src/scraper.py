# Scraper do site do PPCA: home -> categoria Editais -> posts -> filtro.
# Reaproveita as funções e constantes do passo 1 (importa, não copia).

# Biblioteca para fazer requisições HTTP
import requests
# Biblioteca para ler e navegar no HTML
from bs4 import BeautifulSoup
# Função que junta a URL base com um link relativo
from urllib.parse import urljoin
# Biblioteca de expressões regulares
import re

# Funções e constantes do passo 1
from verificar_robots import carregar_robots, pode_acessar, CABECALHOS, URL_BASE

# Padrão de busca: "aluno especial" ou "alunos especiais"
# alunos?      -> "aluno", com "s" opcional
# \s+          -> um ou mais espaços (inclui o espaço especial \xa0)
# especia(l|is) -> "especial" ou "especiais"
PADRAO_ALUNO_ESPECIAL = r'alunos?\s+especia(l|is)'


def baixar_pagina(rp, url):
    # Antes de acessar, consulta o robots.txt
    if not pode_acessar(rp, url):
        # Se o robots.txt proibir, paramos com erro explícito
        raise PermissionError('robots.txt não permite acessar: ' + url)
    # Baixa a página; falha de rede (RequestException) sobe sem tratamento
    resposta = requests.get(url, headers=CABECALHOS, timeout=10)
    # Guarda o código de status
    status = resposta.status_code

    if status == 200:
        # 200: deu certo, devolvemos o HTML da página
        return resposta.text
    elif status == 404:
        # 404: a página não existe
        raise RuntimeError('Página não encontrada (404): ' + url)
    else:
        # Qualquer outro status também interrompe, mostrando o código
        raise RuntimeError('Status ' + str(status) + ' ao acessar: ' + url)


def descobrir_link_editais(html, url_base):
    # Transforma o HTML em um objeto navegável
    soup = BeautifulSoup(html, 'html.parser')
    # Pega só os links (<a>) que têm o atributo href
    links = soup.find_all('a', href=True)

    # Percorre os links um por um
    for link in links:
        # Lê o endereço do link, em minúsculas
        href = link['href'].lower()
        # A categoria do WordPress tem "/category/" no endereço;
        # o link "Editais" do menu leva a uma página fixa, não à categoria
        if '/category/' in href and 'editais' in href:
            # Junta com a URL base para obter o endereço completo
            url_editais = urljoin(url_base, link['href'])
            # Devolve o primeiro link de categoria "editais" encontrado
            return url_editais

    # Se o laço terminou sem achar, paramos com erro explícito
    raise RuntimeError('Categoria "Editais" não encontrada na home: ' + url_base)


def ler_posts(html):
    # Transforma o HTML da categoria em um objeto navegável
    soup = BeautifulSoup(html, 'html.parser')
    # Cada post da categoria fica dentro de uma tag <article>
    artigos = soup.find_all('article')

    # Se não houver nenhum post, o layout mudou (ou a página virou CSR)
    if len(artigos) == 0:
        raise RuntimeError('Nenhum <article> encontrado na página da categoria')

    # Lista que vai guardar os posts lidos
    posts = []

    # Percorre os posts um por um
    for artigo in artigos:
        # O título fica num <h2 class="entry-title">
        h2 = artigo.find('h2', class_='entry-title')
        # Sem título não dá para seguir: paramos com erro explícito
        if h2 is None:
            raise RuntimeError('Post sem <h2 class="entry-title">')
        # Dentro do <h2> está o <a> com o título e o link do post
        a = h2.find('a')
        # Texto do título, sem espaços nas pontas
        titulo = a.get_text().strip()
        # Endereço completo do post
        link = a['href']

        # O resumo fica numa <div class="entry-excerpt">
        div_resumo = artigo.find('div', class_='entry-excerpt')
        # Post sem resumo é possível: guardamos texto vazio
        if div_resumo is None:
            resumo = ''
        else:
            resumo = div_resumo.get_text().strip()

        # A data fica numa tag <time>
        tag_data = artigo.find('time')
        # Sem data, paramos com erro explícito
        if tag_data is None:
            raise RuntimeError('Post sem <time>: ' + link)
        # Lemos o atributo datetime (formato ISO, ex.: 2026-10-28T09:20:01-03:00)
        data = tag_data['datetime']

        # Monta um dicionário com os quatro campos do post
        post = {'titulo': titulo, 'link': link, 'resumo': resumo, 'data': data}
        # Acrescenta o post na lista
        posts.append(post)

    # Devolve a lista de posts
    return posts


def filtrar_aluno_especial(posts):
    # Lista que vai guardar só os posts sobre aluno especial
    encontrados = []

    # Percorre os posts um por um
    for post in posts:
        # Junta título e resumo num único texto para a busca
        texto = post['titulo'] + ' ' + post['resumo']
        # Procura o padrão sem diferenciar maiúsculas/minúsculas
        resultado = re.search(PADRAO_ALUNO_ESPECIAL, texto, re.IGNORECASE)
        # re.search devolve None quando não acha nada
        if resultado is not None:
            # Achou: guarda o post na lista
            encontrados.append(post)

    # Devolve a lista (pode estar vazia, o que não é erro)
    return encontrados


if __name__ == '__main__':
    # Carrega as regras do robots.txt uma única vez
    rp = carregar_robots(URL_BASE)
    # Baixa o HTML da home
    html_home = baixar_pagina(rp, URL_BASE)
    # Procura o link da categoria Editais
    url_editais = descobrir_link_editais(html_home, URL_BASE)
    # Mostra o link encontrado
    print('Link da categoria Editais:', url_editais)
    # Baixa o HTML da categoria (consulta o robots.txt antes)
    html_editais = baixar_pagina(rp, url_editais)
    # Lê os posts da categoria
    posts = ler_posts(html_editais)
    # Mostra quantos posts foram lidos
    print('Posts lidos:', len(posts))
    # Mostra data e título de cada post
    for post in posts:
        print(post['data'][:10], '|', post['titulo'])

    # Filtra só os posts sobre aluno especial
    encontrados = filtrar_aluno_especial(posts)
    # Mostra quantos foram encontrados
    print()
    print('Posts sobre aluno especial:', len(encontrados))
    # Mostra data, título e link de cada um
    for post in encontrados:
        print(post['data'][:10], '|', post['titulo'])
        print('    ', post['link'])
