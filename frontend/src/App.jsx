import React from "react";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import PropertyListPage from "./pages/PropertyListPage.jsx";
import PropertyDetailPage from "./pages/PropertyDetailPage.jsx";
import CheckoutPage from "./pages/CheckoutPage.jsx";
import LinkCheckerPage from "./pages/LinkCheckerPage.jsx";

export default function App() {
  return (
    <BrowserRouter>
      <nav className="nav">
        <Link to="/" className="nav-brand">
          🏠 Naija Homes
        </Link>
        <div className="nav-links">
          <Link to="/">Listings</Link>
          <Link to="/link-checker">Link Safety Checker</Link>
        </div>
      </nav>

      <Routes>
        <Route path="/" element={<PropertyListPage />} />
        <Route path="/properties/:id" element={<PropertyDetailPage />} />
        <Route path="/checkout/:propertyId" element={<CheckoutPage />} />
        <Route path="/link-checker" element={<LinkCheckerPage />} />
      </Routes>
    </BrowserRouter>
  );
}
