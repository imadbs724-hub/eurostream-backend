from flask import Flask, request, jsonify
from flask_cors import CORS
import stripe
import os

app = Flask(__name__)
CORS(app)  # Autorise les requêtes depuis ton site HTML

# ⚠️ Remplace par ta vraie clé secrète Stripe (sk_test_... ou sk_live_...)
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "sk_test_REMPLACE_MOI")

# Prix des offres en centimes (euros)
OFFRES = {
    "Basic":   {"amount": 999,  "label": "EuroStream Pro – Basic"},    # 9,99€
    "Premium": {"amount": 1499, "label": "EuroStream Pro – Premium"},  # 14,99€
    "Ultra":   {"amount": 1999, "label": "EuroStream Pro – Ultra"},    # 19,99€
}

@app.route("/create-payment-intent", methods=["POST"])
def create_payment_intent():
    data = request.get_json()
    offre = data.get("offre")

    if offre not in OFFRES:
        return jsonify({"error": "Offre invalide"}), 400

    try:
        intent = stripe.PaymentIntent.create(
            amount=OFFRES[offre]["amount"],
            currency="eur",
            description=OFFRES[offre]["label"],
            metadata={
                "prenom": data.get("prenom", ""),
                "nom":    data.get("nom", ""),
                "email":  data.get("email", ""),
                "offre":  offre,
            },
            receipt_email=data.get("email"),
        )
        return jsonify({"clientSecret": intent.client_secret})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=False, port=5000)
