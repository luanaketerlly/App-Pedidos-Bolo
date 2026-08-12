import urllib.parse
import pandas as pd
import streamlit as st

st.set_page_config(page_title="FACA SEU PEDIDO 🍰", layout="centered")

st.title("FAÇA SEU PEDIDO 🍰")

# INFORMACOES FIXAS DA VENDEDORA
NUMERO_VENDEDORA = "5511974286547"  # Insira o numero real com DDD
CHAVE_PIX = "119.742.865-47 (CPF) - Gabriele Gonçalves Generoso > Mercado Pago"  # Insira a chave PIX
ENDERECO_RETIRADA = (
    "SQ 19 QUADRA 10 LOTE 50 - CENTRO > CIDADE OCIDENTAL  **Descendo a rua do posto de Gasolina"  # Endereco de retirada
)

# LINKS CSV EXPORTADOS DA PLANILHA DO GOOGLE
URL_BOLOS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=0&single=true&output=csv"
URL_CALDAS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=1291588605&single=true&output=csv"
URL_BAIRROS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=1025588921&single=true&output=csv"


# FUNCAO PARA CARREGAR BOLOS E BAIRROS (QUE TEM PRECO / VALOR)
@st.cache_data(ttl=60)
def carregar_dados_planilha(url, col_nome, col_valor):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip().str.upper()
        df["STATUS"] = df["STATUS"].astype(str).str.strip().str.upper()

        df_disponivel = df[df["STATUS"] == "DISPONIVEL"].copy()

        df_disponivel[col_valor] = (
            df_disponivel[col_valor]
            .astype(str)
            .str.replace(",", ".")
            .astype(float)
        )

        dicionario = dict(
            zip(df_disponivel[col_nome], df_disponivel[col_valor])
        )
        return dicionario
    except Exception:
        return {}


# FUNCAO ESPECIFICA PARA CALDAS GRATUITAS (LE APENAS 'CALDA' E 'STATUS')
@st.cache_data(ttl=60)
def carregar_caldas_gratuitas(url):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip().str.upper()
        df["STATUS"] = df["STATUS"].astype(str).str.strip().str.upper()

        df_disponivel = df[df["STATUS"] == "DISPONIVEL"]

        # Define valor 0.0 para todas as caldas sem precisar da coluna de preco
        dicionario_caldas = {
            calda: 0.0 for calda in df_disponivel["SABOR"].tolist()
        }
        return dicionario_caldas
    except Exception:
        return {}


# BUSCA OS DADOS ATUALIZADOS DAS 3 ABAS
dict_bolos = carregar_dados_planilha(URL_BOLOS_CSV, "SABOR", "PRECO")
dict_caldas = carregar_caldas_gratuitas(URL_CALDAS_CSV)  # <--- USA A NOVA FUNCAO
dict_bairros = carregar_dados_planilha(URL_BAIRROS_CSV, "BAIRRO", "VALOR")

st.info(f"🔑 **CHAVE PIX:** {CHAVE_PIX}")

# 1. SELECAO DO BOLO E DA CALDA
if dict_bolos:
    sabor_selecionado = st.selectbox(
        "Escolha o sabor do bolo:",
        options=list(dict_bolos.keys()),
        format_func=lambda x: f"{x} - R$ {dict_bolos[x]:.2f}".replace(".", ","),
    )
else:
    sabor_selecionado = st.selectbox(
        "Escolha o sabor do bolo:", ["ERRO AO CARREGAR BOLOS"]
    )

if dict_caldas:
    calda_selecionada = st.selectbox(
        "Escolha a calda:", options=list(dict_caldas.keys())
    )
else:
    calda_selecionada = st.selectbox(
        "Escolha a calda:", ["ERRO AO CARREGAR CALDAS"]
    )

# 2. MODO DE ENTREGA OU RETIRADA
entrega = st.radio("Forma de recebimento:", ["Retirada no local", "Entrega"])

bairro_selecionado = ""
endereco_cliente = ""
valor_frete = 0.0

if entrega == "Entrega":
    if dict_bairros:
        bairro_selecionado = st.selectbox(
            "Selecione seu Bairro:",
            options=list(dict_bairros.keys()),
            format_func=lambda x: f"{x} - Taxa: R$ {dict_bairros[x]:.2f}".replace(
                ".", ","
            ),
        )
        valor_frete = float(dict_bairros.get(bairro_selecionado, 0.0))
    else:
        st.error("Nenhum bairro disponível para entrega no momento.")

    endereco_cliente = st.text_input(
        "Rua, Número e Ponto de Referência:",
        placeholder="Ex: Rua 02, Quadra 10, Lote 15 - Próximo à padaria",
        key="input_endereco",
    )
else:
    st.warning(f"📍 **Endereço para retirada:** {ENDERECO_RETIRADA}")

pagamento = st.selectbox(
    "Forma de pagamento:", ["PIX", "Cartão na entrega", "Dinheiro"]
)

# 3. CALCULO DO VALOR TOTAL
preco_bolo = float(dict_bolos.get(sabor_selecionado, 0.0))
preco_calda = float(dict_caldas.get(calda_selecionada, 0.0))
valor_total = preco_bolo + preco_calda + valor_frete

# RESUMO NA TELA
st.markdown("---")
if entrega == "Entrega":
    st.caption(
        f"Bolo: R$ {preco_bolo:.2f} | Calda: Grátis | Frete ({bairro_selecionado}): R$ {valor_frete:.2f}".replace(
            ".", ","
        )
    )
st.subheader(f"💰 **Total do Pedido:** R$ {valor_total:.2f}".replace(".", ","))

btn_enviar = st.button("Gerar Pedido 📲")

# 4. ENVIO DO PEDIDO VIA WHATSAPP
if btn_enviar:
    if entrega == "Entrega" and not endereco_cliente.strip():
        st.error("Por favor, preencha o endereço de entrega antes de enviar!")
    else:
        if entrega == "Retirada no local":
            texto_endereco = f"Retirada no local ({ENDERECO_RETIRADA})"
        else:
            texto_endereco = (
                f"{endereco_cliente.strip()} - Bairro: {bairro_selecionado}"
            )

        mensagem = (
            f"🚨 *NOVO PEDIDO DE BOLO* 🚨\n\n"
            f"🎂 *Bolo:* {sabor_selecionado} (R$ {preco_bolo:.2f})\n"
            f"🍫 *Calda:* {calda_selecionada} (Grátis)\n"
            f"🛵 *Frete ({bairro_selecionado if entrega == 'Entrega' else 'Retirada'}):* R$ {valor_frete:.2f}\n"
            f"💰 *TOTAL:* R$ {valor_total:.2f}\n\n"
            f"📦 *Modo:* {entrega}\n"
            f"📍 *Endereço:* {texto_endereco}\n"
            f"💳 *Pagamento:* {pagamento}\n"
        ).replace(".", ",")

        if pagamento == "PIX":
            mensagem += f"🔑 *Chave PIX:* {CHAVE_PIX}\n"

        mensagem += "\nAguardando confirmação do pedido!"

        mensagem_codificada = urllib.parse.quote(mensagem)
        link_whatsapp = f"https://api.whatsapp.com/send?phone={NUMERO_VENDEDORA}&text={mensagem_codificada}"

        st.success("Pedido gerado com sucesso!")
        st.link_button("📲 Enviar Pedido pelo WhatsApp", link_whatsapp)