import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Ruyani from "./Ruyani";
import ProductDetails from "./ProductDetails";
import { CartProvider } from "./CartContext";
import Combos from "./Combos";

function App() {
  return (
    <CartProvider>
      <Router>
        <Routes>
          <Route path="/" element={<Ruyani />} />
          <Route path="/product/:id" element={<ProductDetails />} />
          <Route path="/combos" element={<Combos />} />
        </Routes>
      </Router>
    </CartProvider>
  );
}

export default App;
