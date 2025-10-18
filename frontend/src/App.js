import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import TranslationTool from "@/components/TranslationTool";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<TranslationTool />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;