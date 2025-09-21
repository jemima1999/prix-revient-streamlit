import streamlit as st
import pandas as pd

st.title("💰 Calculateur de Prix de Revient et Prix de Vente")

# --- Entrée des produits ---
st.header("📦 Produits")
n = st.number_input("Nombre de produits dans la transaction", min_value=1, step=1)

products = []
for i in range(n):
    st.subheader(f"Produit {i+1}")
    name = st.text_input(f"Nom du produit {i+1}", key=f"name_{i}")
    unit_price_usd = st.number_input(f"Prix unitaire (USD) du produit {i+1}", min_value=0.0, step=0.01, key=f"price_{i}")
    qty = st.number_input(f"Quantité du produit {i+1}", min_value=1, step=1, key=f"qty_{i}")
    products.append({"Nom": name, "Prix USD": unit_price_usd, "Quantité": qty})

# --- Frais partagés ---
st.header("🚚 Frais partagés de la transaction")
frais_port_alibaba = st.number_input("Frais de port Alibaba (USD)", min_value=0.0, step=0.01)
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
        # --- Conversion USD -> FCFA ---
        taux_change = montant_fcfa / (total_usd + frais_port_alibaba)
        
        # --- Coûts partagés en FCFA ---
        frais_port_fcfa = frais_port_alibaba * taux_change
        total_shared_fcfa = frais_port_fcfa + transport_international + transport_local + communication

        # --- Calcul du prix de revient par produit ---
        results = []
        for p in products:
            cost_fcfa = p["Prix USD"] * p["Quantité"] * taux_change
            proportion = (p["Prix USD"] * p["Quantité"]) / total_usd
            shared_alloc = proportion * total_shared_fcfa
            prix_revient = (cost_fcfa + shared_alloc) / p["Quantité"]

            # Prix de vente avec différentes marges
            prix_30 = prix_revient * 1.3
            prix_40 = prix_revient * 1.4
            prix_50 = prix_revient * 1.5
            prix_60 = prix_revient * 1.6
            prix_70 = prix_revient * 1.7

            results.append({
                "Produit": p["Nom"],
                "Prix Revient (FCFA)": round(prix_revient, 2),
                "Vente +30%": round(prix_30, 2),
                "Vente +40%": round(prix_40, 2),
                "Vente +50%": round(prix_50, 2),
                "Vente +60%": round(prix_60, 2),
                "Vente +70%": round(prix_70, 2)
            })

        df = pd.DataFrame(results)
        st.subheader("📊 Résultats")
        st.dataframe(df, use_container_width=True)

        # --- Bouton de téléchargement ---
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Télécharger les résultats (CSV)",
            data=csv,
            file_name="resultats_transaction.csv",
            mime="text/csv"
        )
