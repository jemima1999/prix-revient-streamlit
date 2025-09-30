# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import tempfile

# --- Interface Streamlit ---
st.title("💰 Calculateur de Prix de Revient et Prix de Vente")

# Produits
st.header("📦 Produits")
n = st.number_input("Nombre de produits dans la transaction", min_value=1, step=1)

products = []
for i in range(n):
    st.subheader(f"Produit {i+1}")
    name = st.text_input(f"Nom du produit {i+1}", key=f"name_{i}")
    unit_price_usd = st.number_input(f"Prix unitaire (USD) du produit {i+1}", min_value=0.0, step=0.01, key=f"price_{i}")
    qty = st.number_input(f"Quantité du produit {i+1}", min_value=1, step=1, key=f"qty_{i}")
    products.append({"Nom": name, "Prix USD": unit_price_usd, "Quantité": qty})

# Frais partagés
st.header("🚚 Frais partagés de la transaction (trace uniquement)")
frais_port_alibaba = st.number_input("Frais de port Alibaba (USD)", min_value=0.0, step=0.01)
frais_transaction = st.number_input("Frais de transaction bancaire (FCFA)", min_value=0.0, step=0.01)

st.header("🚚 Frais inclus dans les calculs")
transport_international = st.number_input("Transport maritime/aérien (FCFA)", min_value=0.0, step=0.01)
transport_local = st.number_input("Transport local (port/aéroport -> maison) (FCFA)", min_value=0.0, step=0.01)
communication = st.number_input("Frais de communication (FCFA)", min_value=0.0, step=0.01)
montant_fcfa = st.number_input("Montant total payé en FCFA (selon carte VISA)", min_value=0.0, step=0.01)


if st.button("💡 Calculer"):
    # --- Total USD des produits ---
    total_usd = sum(p["Prix USD"] * p["Quantité"] for p in products)
    if total_usd == 0:
        st.error("⚠️ Le total USD des produits ne peut pas être 0.")
    else:
        # --- Conversion USD -> FCFA (hors frais de port) ---
        taux_change = montant_fcfa / total_usd

        # --- Coûts partagés en FCFA ---
        total_shared_fcfa = transport_international + transport_local + communication

        # --- Calcul du prix de revient par produit ---
        results = []
        for p in products:
            cost_fcfa = p["Prix USD"] * p["Quantité"] * taux_change
            proportion = (p["Prix USD"] * p["Quantité"]) / total_usd
            shared_alloc = proportion * total_shared_fcfa
            prix_revient = (cost_fcfa + shared_alloc) / p["Quantité"]

            # Prix de vente avec différentes marges
            result = {
                "Produit": p["Nom"],
                "Prix Revient (FCFA)": round(prix_revient, 2),
                "Vente +30%": round(prix_revient * 1.3, 2),
                "Vente +40%": round(prix_revient * 1.4, 2),
                "Vente +50%": round(prix_revient * 1.5, 2),
                "Vente +60%": round(prix_revient * 1.6, 2),
                "Vente +70%": round(prix_revient * 1.7, 2),
            }
            results.append(result)

        df = pd.DataFrame(results)

        # --- Onglet trace ---
        trace_data = {
            "Frais Port Alibaba (USD)": [frais_port_alibaba],
            "Frais Transaction (FCFA)": [frais_transaction],
            "Transport International (FCFA)": [transport_international],
            "Transport Local (FCFA)": [transport_local],
            "Communication (FCFA)": [communication],
            "Montant Carte (FCFA)": [montant_fcfa],
            "Taux de change appliqué": [round(taux_change, 4)]
        }
        trace_df = pd.DataFrame(trace_data)

        # --- Export Excel avec 2 onglets ---
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
        with pd.ExcelWriter(temp_file.name, engine="xlsxwriter") as writer:
            df.to_excel(writer, sheet_name="Produits", index=False)
            trace_df.to_excel(writer, sheet_name="Trace", index=False)

        st.subheader("📊 Résultats")
        st.dataframe(df, use_container_width=True)

        # --- Bouton de téléchargement ---
        with open(temp_file.name, "rb") as f:
            st.download_button(
                label="⬇️ Télécharger les résultats en Excel",
                data=f,
                file_name="resultats_transaction.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        st.success("✅ Résultats calculés et disponibles au téléchargement !")
