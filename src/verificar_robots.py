# Módulo que consulta o robots.txt antes de acessar qualquer página do site.
# Os outros passos do projeto importam as funções daqui (não copiam).

# Biblioteca para fazer requisições HTTP
import requests
# Leitor de robots.txt da biblioteca padrão do Python
from urllib.robotparser import RobotFileParser

# Única URL fixa do projeto
URL_BASE = 'https://ppca.unb.br/'

# Cabeçalhos enviados em toda requisição (identifica o robô de forma genérica)
CABECALHOS = {
    'User-Agent': 'Mozilla/5.0 (compatible; monitor-aluno-especial-ppca/0.1; projeto de estudo)'
}


def carregar_robots(url_base):
    # Monta o endereço do robots.txt a partir da URL base
    url_robots = url_base.rstrip('/') + '/robots.txt'
    # Baixa o robots.txt; falha de rede (RequestException) sobe sem tratamento
    resposta = requests.get(url_robots, headers=CABECALHOS, timeout=10)
    # Guarda o código de status para decidir o que fazer
    status = resposta.status_code
    # Cria o leitor de robots.txt vazio
    rp = RobotFileParser()

    # Regra baseada na RFC 9309, seção 2.3.1
    if status == 200:
        # 200: o arquivo existe, então lemos as regras linha a linha
        rp.parse(resposta.text.splitlines())
    elif 400 <= status <= 499:
        # 4xx: o site não tem robots.txt, então tudo fica liberado
        print('Aviso: robots.txt indisponível (status', status, '); acesso liberado.')
        rp.parse([])
    elif 500 <= status <= 599:
        # 5xx: o servidor falhou; paramos com erro explícito
        raise RuntimeError('Erro no servidor ao ler robots.txt: status ' + str(status))
    else:
        # Qualquer outro status é inesperado; também paramos com erro explícito
        raise RuntimeError('Status inesperado ao ler robots.txt: status ' + str(status))

    # Devolve o leitor pronto para consulta
    return rp


def pode_acessar(rp, url):
    # Pergunta ao leitor se qualquer robô ('*') pode acessar a URL
    permitido = rp.can_fetch('*', url)
    # Devolve True (pode) ou False (não pode)
    return permitido


if __name__ == '__main__':
    # Teste rápido: carrega o robots.txt do PPCA
    rp = carregar_robots(URL_BASE)
    # Verifica se a home pode ser acessada
    resultado = pode_acessar(rp, URL_BASE)
    # Mostra o resultado no terminal
    print('Pode acessar', URL_BASE, '?', resultado)
