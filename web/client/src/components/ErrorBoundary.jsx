import React from "react";

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  render() {
    if (this.state.error) {
      return (
        <main className="page">
          <section className="panel wide">
            <h1>Uygulama yüklenemedi</h1>
            <p>Tarayıcıda eski oturum verisi kalmış olabilir. Aşağıdaki buton verileri temizleyip sayfayı yeniler.</p>
            <pre>{this.state.error.message}</pre>
            <button
              className="primary-button"
              onClick={() => {
                localStorage.clear();
                window.location.href = "/login";
              }}
            >
              Oturumu temizle ve yeniden aç
            </button>
          </section>
        </main>
      );
    }

    return this.props.children;
  }
}
