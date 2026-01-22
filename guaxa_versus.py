import random

# Ações
NENHUMA = 0
ATACAR = 1
ANALISAR = 2
ACUMULAR_CENTELHA = 3
ATIVAR_HABILIDADE = 4

# Tipos de estratégias
ESTRATEGIA_ATAQUE_SEMPRE = 1
ESTRATEGIA_ATAQUE_APOS_3_DICAS = 2
ESTRATEGIA_ATAQUE_APOS_MAX_DICAS_OPONENTE = 3
ESTRATEGIA_OLHO_POR_OLHO = 4
ESTRATEGIA_ANTI_ANALISE = 5
ESTRATEGIA_MAX_COMBO = 6


class Personagem:
    def __init__(self, atributo, max_pontos_vida, max_dicas, estrategia):
        self.atributo = atributo
        self.pv = max_pontos_vida
        self.max_pv = max_pontos_vida
        self.qtd_dicas = max_dicas
        self.qtd_dicas_descobertas = 0
        self.qtd_dado = 2
        self.estrategia = estrategia
        self.ultima_acao = NENHUMA

    def esta_ferido(self):
        return self.pv <= self.max_pv / 2
    
    def pega_qtd_dado(self, config):
        if self.esta_ferido():
            return config["qtd_dado_ferido"]
        return self.qtd_dado
    
    def rolar_dados(self, qtd):
        return [random.randint(1, 6) for _ in range(qtd)]
    
    def atacar(self, config):
        dano = 0
        gatilho_combo = False
        qtd_dados = self.pega_qtd_dado(config)
        for d in self.rolar_dados(qtd_dados):
            if d <= self.atributo:
                dano += 1 + self.qtd_dicas_descobertas
            if d == self.atributo: # crítico
                gatilho_combo = True
                dano += 1 + self.qtd_dicas_descobertas             
        return dano, gatilho_combo

    def analisar(self, config):
        novas_dicas = 0
        gatilho_combo = False
        qtd_dados = self.pega_qtd_dado(config)
        for d in self.rolar_dados(qtd_dados):
            if d >= self.atributo:
                novas_dicas += 1
            if d == self.atributo: # critico
                gatilho_combo = True
                novas_dicas += 1
        return novas_dicas, gatilho_combo
    
    def escolher_acao(self, acao_atual, oponente, config):

        if self.estrategia == ESTRATEGIA_ATAQUE_SEMPRE:
            return ATACAR
            
        elif self.estrategia == ESTRATEGIA_ATAQUE_APOS_3_DICAS:
            if self.qtd_dicas_descobertas >= 3:
                return ATACAR
            else:
                return ANALISAR 
                           
        elif self.estrategia == ESTRATEGIA_ATAQUE_APOS_MAX_DICAS_OPONENTE:
            if self.qtd_dicas_descobertas >= oponente.qtd_dicas:
                return ATACAR
            else:
                return ANALISAR
            
        elif self.estrategia == ESTRATEGIA_OLHO_POR_OLHO:
            # garante que o jogo termina
            if self.qtd_dicas_descobertas >= oponente.qtd_dicas:
                return ATACAR
            
            # reage ao ataque
            if oponente.ultima_acao == ATACAR:
                return ATACAR
            else:
                return ANALISAR
        
        elif self.estrategia == ESTRATEGIA_ANTI_ANALISE:
            # garante que o jogo termina
            if self.qtd_dicas_descobertas >= oponente.qtd_dicas:
                return ATACAR

            if oponente.qtd_dicas > 0:
                return ATACAR
            else:
                return ANALISAR
            
        elif self.estrategia == ESTRATEGIA_MAX_COMBO:
            # garante que o jogo termina
            if self.qtd_dicas_descobertas >= oponente.qtd_dicas:
                return ATACAR

            if self.atributo <= 3:
                return ANALISAR
            else:
                return ATACAR
            
        else:
            return ATACAR

def resolver_ataque(jogador, oponente, config):
    dano = 0
    gatilho_combo = False

    dano, gatilho_combo = jogador.atacar(config)

    oponente.pv -= dano
    return gatilho_combo

def resolver_analise(jogador, oponente, config):
    novas_dicas = 0
    gatilho_combo = False

    novas_dicas, gatilho_combo = jogador.analisar(config)

    jogador.qtd_dicas_descobertas = min(jogador.qtd_dicas_descobertas + novas_dicas, oponente.qtd_dicas)
    return gatilho_combo

def executar_acao(acao, jogador, oponente, config):
    combos = 0
    gatilho_combo = True
    while gatilho_combo:
        
        if acao == ATACAR:
            gatilho_combo = resolver_ataque(jogador, oponente, config)
            jogador.ultima_acao = ATACAR
        elif acao == ANALISAR:
            gatilho_combo = resolver_analise(jogador, oponente, config)
            jogador.ultima_acao = ANALISAR
        elif acao == ACUMULAR_CENTELHA:
            gatilho_combo = False
        elif acao == ATIVAR_HABILIDADE:
            gatilho_combo = False
        else:
            gatilho_combo = False

        if gatilho_combo:
            combos += 1
            
        if config["combo"] == "1x":
            break
    
    return combos

def iniciar_turno(jogador, oponente, config):
    combos = 0
    qtd_acoes = config["acoes_por_turno"]
    for acao_atual in range(qtd_acoes):

        if oponente.pv <= 0:
            return combos
        
        acao = jogador.escolher_acao(acao_atual, oponente, config)

        combos += executar_acao(acao, jogador, oponente, config)
    return combos

def simular_partida(p1, p2, config):

    personagem1 = Personagem(p1.atributo, p1.pv, p1.qtd_dicas, p1.estrategia)
    personagem2 = Personagem(p2.atributo, p2.pv, p2.qtd_dicas, p2.estrategia)
    
    atual, proximo = personagem1, personagem2
    turnos = 0
    combos = 0

    while personagem1.pv > 0 and personagem2.pv > 0:
        combos += iniciar_turno(atual, proximo, config)
        atual, proximo = proximo, atual
        if atual == personagem1:
            turnos += 1

    return personagem1.pv > 0, turnos, combos

def monte_carlo(p1, p2, config, partidas=10000):
    vitorias = 0
    total_turnos = 0
    total_combos = 0

    for _ in range(partidas):

        personagem1 = Personagem(p1.atributo, p1.pv, p1.qtd_dicas, p1.estrategia)
        personagem2 = Personagem(p2.atributo, p2.pv, p2.qtd_dicas, p2.estrategia)

        vitoria, turnos, combos = simular_partida(personagem1, personagem2, config)

        if vitoria:
            vitorias += 1

        total_turnos += turnos
        total_combos += combos

    return vitorias / partidas, total_turnos / partidas, total_combos / partidas


cenarios = [
    ("A", 1, 1, "1x", 3),
    ("B", 1, 1, "ex", 3),
    ("C", 1, 3, "1x", 3),
    ("D", 1, 3, "ex", 3),
    ("E", 2, 1, "1x", 3),
    ("F", 2, 1, "ex", 3),
    ("G", 2, 3, "1x", 3),
    ("H", 2, 3, "ex", 3),
]

PARTIDAS = 20000

for modelo, acoes_por_turno, ferido, combo, max_dicas in cenarios:
    config = {
        "Modelo": modelo,
        "acoes_por_turno": acoes_por_turno,
        "qtd_dado_ferido": ferido,
        "combo": combo,
        "max_dicas": max_dicas
    }

    print(f"Modelo {modelo}: Ações por turno {acoes_por_turno} | Ferido {ferido}d6 | Combo {combo} | Maximo de dicas {max_dicas} ")

    print(f"Estatégia 1 - ESTRATEGIA_ATAQUE_APOS_3_DICAS ")         
    print(f"Estatégia 2 - ESTRATEGIA_ATAQUE_APOS_3_DICAS ")

    ATRIBUTOS = [2,3,4,5]

    for a1 in ATRIBUTOS:

        for a2 in ATRIBUTOS:

            jogador1 = Personagem(a1, 15, config["max_dicas"], ESTRATEGIA_ATAQUE_APOS_3_DICAS)
            jogador2 = Personagem(a2, 15, config["max_dicas"], ESTRATEGIA_ATAQUE_APOS_3_DICAS)

            razao_vitorias, razao_turnos, razao_combos = monte_carlo(jogador1, jogador2, config, PARTIDAS)

            print(f"  => A{a1} contra A{a2}: Vitórias {razao_vitorias*100:05.2f}% | Turnos {razao_turnos.__ceil__():02d} | Combos {razao_combos.__ceil__():02d}")

        


    
