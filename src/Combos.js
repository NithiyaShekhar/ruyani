
import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useCart } from "./CartContext";
import "./combos.css";

const soapOptions = [
  "Rose Petals Soap",
  "Red Wine Soap",
  "Charcoal Soap",
  "Kuppaimeni Soap",
  "Kumkumadi Soap",
  "Manjista Soap",
];

const facewashOptions = [
  "Coffee Glow Facewash",
  "Kumkumadi Facewash",
];

const combos = [
  {
    combo_code: "natural-freshness-trio",
    name: "Natural Freshness Trio",
    description: "A refreshing trio for your everyday natural skincare routine.",
    images: [
      "/images/Rosepetalssoap.webp",
      "/images/redwine soap.webp",
      "/images/charcoalsoap.webp",
    ],
    products: ["Rose Petals Soap", "Red Wine Soap", "Charcoal Soap"],
    price: 299,
    originalPrice: 330,
    savings: 31,
    badge: "Customer Favourite",
    type: "fixed",
  },
  {
    combo_code: "herbal-soap-lovers",
    name: "Herbal Soap Lovers Combo",
    description: "Four handcrafted soaps inspired by traditional herbal care.",
    images: [
      "/images/kuppaimenisoap.webp",
      "/images/kumkumadi soap.webp",
      "/images/manjistasoap.webp",
      "/images/Rosepetalssoap.webp",
    ],
    products: [
      "Kuppaimeni Soap",
      "Kumkumadi Soap",
      "Manjista Soap",
      "Rose Petals Soap",
    ],
    price: 399,
    originalPrice: 440,
    savings: 41,
    badge: "Best Value",
    type: "fixed",
  },
  {
    combo_code: "complete-soap-collection",
    name: "Complete Ruyani Soap Collection",
    description: "Discover all six of our handcrafted soap varieties in one collection.",
    images: [
      "/images/kuppaimenisoap.webp",
      "/images/redwine soap.webp",
      "/images/manjistasoap.webp",
      "/images/charcoalsoap.webp",
      "/images/kumkumadi soap.webp",
      "/images/Rosepetalssoap.webp",
    ],
    products: soapOptions,
    price: 609,
    originalPrice: 660,
    savings: 51,
    badge: "Complete Collection",
    type: "fixed",
  },
  {
    combo_code: "daily-freshness",
    name: "Daily Freshness",
    description: "Build your everyday skincare routine.",
    images: [
      "/images/Rosepetalssoap.webp",
      "/images/kumkumadi soap.webp",
      "/images/Coffeefacewash.png",
    ],
    price: 415,
    type: "daily",
  },
  {
    combo_code: "herbal-hair-care",
    name: "Herbal Hair Care",
    description: "A nourishing trio for your hair-care routine.",
    images: [
      "/images/shikakaishampoo.png",
      "/images/hairpack.png",
      "/images/herbal hairoil.png",
    ],
    products: [
      "Shikakai Shampoo",
      "Herbal Hair Pack",
      "Hair Oil",
    ],
    price: 500,
    type: "fixed",
  },
  {
    combo_code: "premium-glow",
    name: "Premium Glow",
    description: "A complete Kumkumadi-inspired skincare collection.",
    images: [
      "/images/kumkumserum.png",
      "/images/kumcream.png",
      "/images/beetroot_lipbalm.png",
    ],
    products: [
      "Kumkumadi Serum",
      "Kumkumadi Glow Cream",
    ],
    price: 660,
    type: "premium",
  },
  {
    combo_code: "soap-lovers",
    name: "Soap Lovers",
    description: "Choose any three soaps from our handcrafted collection.",
    images: [
      "/images/kuppaimenisoap.webp",
      "/images/redwine soap.webp",
      "/images/charcoalsoap.webp",
    ],
    price: 330,
    type: "custom-soaps",
  },
];

function ComboCard({ combo, onAdd, cartItem }) {
  const [soapOne, setSoapOne] = useState(soapOptions[0]);
  const [soapTwo, setSoapTwo] = useState(soapOptions[1]);
  const [soapThree, setSoapThree] = useState(soapOptions[2]);
  const [facewash, setFacewash] = useState(facewashOptions[0]);
  const [lipBalm, setLipBalm] = useState("Beetroot Lip Balm");

  const selectedProducts =
    combo.type === "daily"
      ? [soapOne, soapTwo, facewash]
      : combo.type === "premium"
      ? ["Kumkumadi Serum", "Kumkumadi Glow Cream", lipBalm]
      : combo.type === "custom-soaps"
      ? [soapOne, soapTwo, soapThree]
      : combo.products;

  const handleAdd = () => {
    onAdd({
      ...combo,
      selectedProducts,
      variantKey: `${combo.combo_code}-${selectedProducts.join("-")}`,
    });
  };

  return (
    <article className="combo-card">
      {combo.badge && (
        <span className="combo-badge">{combo.badge}</span>
      )}

      <div className="combo-image">
        {combo.images.map((image, index) => (
          <img
            key={`${combo.combo_code}-${index}`}
            src={image}
            alt={`${combo.name} product ${index + 1}`}
            loading="lazy"
          />
        ))}
      </div>

      <div className="combo-content">
        <h3>{combo.name}</h3>
        <p className="combo-description">{combo.description}</p>

        {combo.type === "daily" && (
          <div className="combo-options">
            <label>Choose your first soap</label>
            <select value={soapOne} onChange={(e) => setSoapOne(e.target.value)}>
              {soapOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>

            <label>Choose your second soap</label>
            <select value={soapTwo} onChange={(e) => setSoapTwo(e.target.value)}>
              {soapOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>

            <label>Choose one face wash</label>
            <select value={facewash} onChange={(e) => setFacewash(e.target.value)}>
              {facewashOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </div>
        )}

        {combo.type === "premium" && (
          <div className="combo-options">
            <label>Choose your lip balm</label>
            <select value={lipBalm} onChange={(e) => setLipBalm(e.target.value)}>
              <option>Beetroot Lip Balm</option>
              <option>Berry Red Lip Balm</option>
            </select>
          </div>
        )}

        {combo.type === "custom-soaps" && (
          <div className="combo-options">
            <label>Choose your first soap</label>
            <select value={soapOne} onChange={(e) => setSoapOne(e.target.value)}>
              {soapOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>

            <label>Choose your second soap</label>
            <select value={soapTwo} onChange={(e) => setSoapTwo(e.target.value)}>
              {soapOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>

            <label>Choose your third soap</label>
            <select value={soapThree} onChange={(e) => setSoapThree(e.target.value)}>
              {soapOptions.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </div>
        )}

        {combo.type === "fixed" && (
          <div className="combo-includes">
            <strong>What's Included?</strong>
            <ul>
              {combo.products.map((product) => (
                <li key={product}>{product}</li>
              ))}
            </ul>
          </div>
        )}

        <div className="combo-price">
          {combo.originalPrice && (
            <span className="combo-old-price">₹{combo.originalPrice}</span>
          )}
          <strong>₹{combo.price}</strong>
          {combo.savings && (
            <span className="combo-saving">Save ₹{combo.savings}</span>
          )}
        </div>

        <button className="combo-add-button" onClick={handleAdd}>
          {cartItem ? "Add Another Combo" : "Add Combo to Cart"}
        </button>

        {cartItem && (
          <p className="combo-added-message">✓ Added to your cart</p>
        )}
      </div>
    </article>
  );
}

export default function Combos() {
  const { comboCart, addCombo } = useCart();

  const soapCombos = combos.slice(0, 3);
  const careCombos = combos.slice(3);

  const renderCombo = (combo) => {
    const cartItem = comboCart.find(
      (item) => item.combo_code === combo.combo_code
    );


    return (
      <ComboCard
        key={combo.combo_code}
        combo={combo}
        onAdd={addCombo}
        cartItem={cartItem}
      />
    );
  };

  return (
    <main className="combos-page">
      <nav className="combos-navbar">
        <Link to="/" className="combos-logo">RUYANI NATURALS</Link>
        <Link to="/" className="back-home">← Back to Home</Link>
      </nav>

      <header className="combos-hero">
        <h1>RUYANI NATURALS</h1>
        <p>Crafted for Life's Essentials</p>
        <span>Thoughtfully curated natural care collections</span>
      </header>

      <section className="combos-section">
        <div className="combo-section-heading">
          <span />
          <h2>Soap Collections</h2>
          <span />
        </div>

        <div className="combos-grid soap-grid">
          {soapCombos.map(renderCombo)}
        </div>
      </section>

      <section className="combos-section">
        <div className="combo-section-heading">
          <span />
          <h2>Complete Care Collections</h2>
          <span />
        </div>

        <div className="combos-grid care-grid">
          {careCombos.map(renderCombo)}
        </div>
      </section>

      <footer className="combos-footer">
        <h3>RUYANI NATURALS</h3>
        <p>Crafted for Life's Essentials</p>
        <Link to="/">Continue Shopping</Link>
      </footer>
    </main>
  );
}
