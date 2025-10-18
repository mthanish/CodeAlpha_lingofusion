import { useState, useEffect } from "react";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { toast } from "sonner";
import { Copy, ArrowLeftRight, Volume2, Languages, History } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TranslationTool = () => {
  const [sourceText, setSourceText] = useState("");
  const [translatedText, setTranslatedText] = useState("");
  const [transliteration, setTransliteration] = useState("");
  const [sourceLang, setSourceLang] = useState("auto");
  const [targetLang, setTargetLang] = useState("es");
  const [languages, setLanguages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    fetchLanguages();
    fetchHistory();
  }, []);

  const fetchLanguages = async () => {
    try {
      const response = await axios.get(`${API}/languages`);
      setLanguages(response.data);
    } catch (error) {
      console.error("Error fetching languages:", error);
      toast.error("Failed to load languages");
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API}/history?limit=5`);
      setHistory(response.data);
    } catch (error) {
      console.error("Error fetching history:", error);
    }
  };

  const handleTranslate = async () => {
    if (!sourceText.trim()) {
      toast.error("Please enter text to translate");
      return;
    }

    if (sourceLang === targetLang && sourceLang !== "auto") {
      toast.error("Source and target languages cannot be the same");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/translate`, {
        text: sourceText,
        source_lang: sourceLang,
        target_lang: targetLang,
      });
      setTranslatedText(response.data.translated_text);
      setTransliteration(response.data.transliteration || "");
      toast.success("Translation completed!");
      fetchHistory();
    } catch (error) {
      console.error("Translation error:", error);
      toast.error(error.response?.data?.detail || "Translation failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSwapLanguages = () => {
    if (sourceLang === "auto") {
      toast.error("Cannot swap when source is Auto Detect");
      return;
    }
    setSourceLang(targetLang);
    setTargetLang(sourceLang);
    setSourceText(translatedText);
    setTranslatedText(sourceText);
    setTransliteration("");
  };

  const handleCopy = () => {
    if (!translatedText) {
      toast.error("No text to copy");
      return;
    }
    navigator.clipboard.writeText(translatedText);
    toast.success("Copied to clipboard!");
  };

  const handleSpeak = () => {
    if (!translatedText) {
      toast.error("No text to speak");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(translatedText);
    utterance.lang = targetLang;
    window.speechSynthesis.speak(utterance);
  };

  const loadHistoryItem = (item) => {
    setSourceText(item.original_text);
    setTranslatedText(item.translated_text);
    setTransliteration(item.transliteration || "");
    setSourceLang(item.source_lang);
    setTargetLang(item.target_lang);
    setShowHistory(false);
  };

  return (
    <div className="translation-container">
      <div className="translation-wrapper">
        {/* Header */}
        <div className="translation-header">
          <div className="header-content">
            <div className="logo-section">
              <div className="logo-icon">
                <Languages size={32} />
              </div>
              <div>
                <h1 className="app-title">LingoFusion</h1>
                <p className="app-subtitle">Translate text across 20+ languages instantly</p>
              </div>
            </div>
            <Button
              data-testid="history-toggle-btn"
              variant="outline"
              onClick={() => setShowHistory(!showHistory)}
              className="history-btn"
            >
              <History size={18} />
              History
            </Button>
          </div>
        </div>

        <div className="main-content">
          {/* History Sidebar */}
          {showHistory && (
            <Card className="history-card" data-testid="history-sidebar">
              <CardHeader>
                <CardTitle>Recent Translations</CardTitle>
                <CardDescription>Click to load a previous translation</CardDescription>
              </CardHeader>
              <CardContent>
                {history.length === 0 ? (
                  <p className="no-history">No history yet</p>
                ) : (
                  <div className="history-list">
                    {history.map((item) => (
                      <div
                        key={item.id}
                        data-testid={`history-item-${item.id}`}
                        className="history-item"
                        onClick={() => loadHistoryItem(item)}
                      >
                        <div className="history-item-langs">
                          {item.source_lang} → {item.target_lang}
                        </div>
                        <div className="history-item-text">{item.original_text}</div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Translation Interface */}
          <div className="translation-main">
            <Card className="translation-card">
              <CardContent className="translation-content">
                {/* Language Selectors */}
                <div className="language-selector-row">
                  <div className="language-selector">
                    <label className="selector-label">From</label>
                    <Select value={sourceLang} onValueChange={setSourceLang}>
                      <SelectTrigger data-testid="source-lang-select" className="lang-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {languages.map((lang) => (
                          <SelectItem key={lang.code} value={lang.code}>
                            {lang.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <Button
                    data-testid="swap-languages-btn"
                    variant="ghost"
                    size="icon"
                    onClick={handleSwapLanguages}
                    className="swap-btn"
                    disabled={sourceLang === "auto"}
                  >
                    <ArrowLeftRight size={20} />
                  </Button>

                  <div className="language-selector">
                    <label className="selector-label">To</label>
                    <Select value={targetLang} onValueChange={setTargetLang}>
                      <SelectTrigger data-testid="target-lang-select" className="lang-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {languages.filter(lang => lang.code !== "auto").map((lang) => (
                          <SelectItem key={lang.code} value={lang.code}>
                            {lang.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                {/* Input Section */}
                <div className="input-section">
                  <div className="textarea-wrapper">
                    <Textarea
                      data-testid="source-text-input"
                      placeholder="Enter text to translate..."
                      value={sourceText}
                      onChange={(e) => setSourceText(e.target.value)}
                      className="translation-textarea"
                      rows={6}
                    />
                    <div className="char-count">{sourceText.length} characters</div>
                  </div>

                  <Button
                    data-testid="translate-btn"
                    onClick={handleTranslate}
                    disabled={loading || !sourceText.trim()}
                    className="translate-button"
                  >
                    {loading ? "Translating..." : "Translate"}
                  </Button>
                </div>

                {/* Output Section */}
                {translatedText && (
                  <div className="output-section">
                    <div className="output-header">
                      <span className="output-label">Translation</span>
                      <div className="output-actions">
                        <Button
                          data-testid="copy-btn"
                          variant="ghost"
                          size="sm"
                          onClick={handleCopy}
                          className="action-btn"
                        >
                          <Copy size={16} />
                          Copy
                        </Button>
                        <Button
                          data-testid="speak-btn"
                          variant="ghost"
                          size="sm"
                          onClick={handleSpeak}
                          className="action-btn"
                        >
                          <Volume2 size={16} />
                          Speak
                        </Button>
                      </div>
                    </div>
                    <div className="translated-text" data-testid="translated-text-output">
                      {translatedText}
                    </div>
                    {transliteration && (
                      <div className="transliteration-text" data-testid="transliteration-output">
                        <span className="transliteration-label">Transliteration:</span> {transliteration}
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TranslationTool;