import html
import textwrap
import pandas as pd
import streamlit as st
from PIL import Image

import detector as det

st.set_page_config(
    page_title="Deteksi Jenis Sampah Cerdas",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_resource(show_spinner="Memuat model...")
def get_model():
    return det.load_model("model.keras")


CLASS_INFO = {
    "Recyclable": {
        "var": "var(--sk-recyclable)",
        "example": "Plastik, kertas, kardus, kaca, dan kaleng daur ulang.",
        "icon": "recycle",
    },
    "Electronic": {
        "var": "var(--sk-electronic)",
        "example": "Perangkat elektronik, kabel, baterai, dan komponen listrik.",
        "icon": "plug",
    },
    "Organic": {
        "var": "var(--sk-organic)",
        "example": "Sisa makanan, daun, dan bahan yang bisa terurai.",
        "icon": "leaf",
    },
}


def svg_icon(name: str, size: int = 24) -> str:
    """Ikon SVG garis milik sendiri: goresan 2px, ujung bulat."""
    paths = {
        "camera": (
            '<path d="M14.5 4h-5L7.5 6H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-3.5L14.5 4z"/>'
            '<circle cx="12" cy="13" r="3.5"/>'
        ),
        "recycle": (
            '<path d="M7 19H4.815a1.83 1.83 0 0 1-1.57-.881 1.785 1.785 0 0 1-.004-1.784L7.196 9.5"/>'
            '<path d="M11 19h8.2a1.8 1.8 0 0 0 1.55-.88l1.2-2.06a1.8 1.8 0 0 0 0-1.8L19.5 10"/>'
            '<path d="M14 6.5 12 3a1.8 1.8 0 0 0-3.1 0L6.8 6.6"/>'
            '<path d="m9.5 16.5-2.5 2.5 2.5 2.5"/>'
            '<path d="m17 12.5 2.5-2.5-3.4-.7"/>'
            '<path d="m11 6.5 3 .5-.7 3"/>'
        ),
        "plug": (
            '<path d="M12 22v-5"/>'
            '<path d="M9 8V2"/>'
            '<path d="M15 8V2"/>'
            '<path d="M18 8v5a6 6 0 0 1-12 0V8Z"/>'
        ),
        "leaf": (
            '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>'
            '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>'
        ),
        "info": (
            '<circle cx="12" cy="12" r="10"/>'
            '<path d="M12 16v-4"/>'
            '<path d="M12 8h.01"/>'
        ),
    }
    inner = paths[name]
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


def render_sk(markup: str) -> None:
    """Render HTML blok sk- tanpa indentasi agar tidak diparse sebagai blok kode."""
    lines = [line.lstrip() for line in textwrap.dedent(markup).strip().splitlines()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def fmt_pct(value: float) -> str:
    return f"{value * 100:.1f}%".replace(".", ",")


def sk_note(message: str) -> str:
    safe_msg = html.escape(message)
    return (
        '<div class="sk-wrap">'
        '<div class="sk-note" role="note">'
        f'<span class="sk-note-icon">{svg_icon("info", 24)}</span>'
        f'<p class="sk-note-text">{safe_msg}</p>'
        "</div>"
        "</div>"
    )


render_sk(
    """
    <style>
    :root {
        --sk-ink: #14241C;
        --sk-paper: #F5F7F4;
        --sk-panel: #FFFFFF;
        --sk-line: #D9DFD9;
        --sk-muted: #56635B;
        --sk-recyclable: #1F5FBF;
        --sk-electronic: #C62F2F;
        --sk-organic: #2A7D46;
        --sk-unsure: #5E6A64;
    }

    .sk-wrap {
        max-width: 1100px;
        width: 100%;
        font-family: 'InstrumentSans', sans-serif;
        color: var(--sk-ink);
        text-align: left;
        box-sizing: border-box;
    }

    .sk-wrap * {
        box-sizing: border-box;
    }

    .sk-wrap a:focus-visible,
    .sk-wrap button:focus-visible {
        outline: 2px solid var(--sk-ink);
        outline-offset: 2px;
        transition: outline-offset 120ms ease-out;
    }

    .sk-mast {
        max-width: 1100px;
        width: 100%;
        padding: 8px 0 16px 0;
        border-bottom: 1px solid var(--sk-line);
        margin-bottom: 32px;
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 16px;
        flex-wrap: wrap;
        font-family: 'InstrumentSans', sans-serif;
    }

    .sk-mast-title {
        margin: 0;
        font-family: 'Bricolage', sans-serif;
        font-size: 36px;
        font-weight: 800;
        line-height: 1.1;
        color: var(--sk-ink);
    }

    .sk-legend {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
    }

    .sk-legend-item {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-ink);
        white-space: nowrap;
    }

    .sk-dot {
        width: 10px;
        height: 10px;
        border-radius: 999px;
        display: inline-block;
        flex-shrink: 0;
    }

    .sk-sec-title {
        margin: 24px 0 16px 0;
        font-family: 'Bricolage', sans-serif;
        font-size: 22px;
        font-weight: 700;
        line-height: 1.25;
        color: var(--sk-ink);
    }

    .sk-body {
        margin: 0;
        font-size: 16px;
        font-weight: 400;
        line-height: 1.6;
        color: var(--sk-ink);
        max-width: 70ch;
    }

    .sk-muted {
        margin: 0;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-muted);
        max-width: 70ch;
    }

    .sk-empty {
        background-color: var(--sk-panel);
        border: 1px dashed var(--sk-line);
        border-radius: 12px;
        padding: 24px;
        text-align: left;
        display: flex;
        align-items: flex-start;
        gap: 16px;
    }

    .sk-empty-icon {
        color: var(--sk-ink);
        display: inline-flex;
        flex-shrink: 0;
        margin-top: 2px;
    }

    .sk-empty-title {
        margin: 0 0 8px 0;
        font-family: 'Bricolage', sans-serif;
        font-size: 22px;
        font-weight: 700;
        line-height: 1.25;
        color: var(--sk-ink);
    }

    .sk-empty-desc {
        margin: 0;
        font-size: 16px;
        font-weight: 400;
        line-height: 1.6;
        color: var(--sk-muted);
        max-width: 70ch;
    }

    .sk-upload-hint {
        padding: 16px 0 0 0;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-muted);
        max-width: 70ch;
    }

    .sk-section-gap {
        height: 48px;
    }

    .sk-pair-label {
        margin: 0 0 8px 0;
        font-family: 'InstrumentSans', sans-serif;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-muted);
    }

    .sk-note {
        background-color: var(--sk-panel);
        border: 1px solid var(--sk-line);
        border-radius: 12px;
        padding: 16px 24px;
        margin: 16px 0 0 0;
        display: flex;
        align-items: flex-start;
        gap: 16px;
    }

    .sk-note-icon {
        color: var(--sk-ink);
        display: inline-flex;
        flex-shrink: 0;
        margin-top: 2px;
    }

    .sk-note-text {
        margin: 0;
        font-size: 16px;
        font-weight: 400;
        line-height: 1.6;
        color: var(--sk-ink);
        max-width: 70ch;
    }

    .sk-panel-list {
        display: flex;
        flex-direction: column;
        gap: 16px;
        margin-top: 16px;
    }

    .sk-panel-item {
        background-color: var(--sk-panel);
        border: 1px solid var(--sk-line);
        border-radius: 12px;
        padding: 24px;
    }

    .sk-panel-item-head {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
        font-family: 'Bricolage', sans-serif;
        font-size: 18px;
        font-weight: 700;
        line-height: 1.25;
        color: var(--sk-ink);
    }

    .sk-foot {
        max-width: 1100px;
        width: 100%;
        margin-top: 48px;
        padding-top: 16px;
        border-top: 1px solid var(--sk-line);
        font-family: 'InstrumentSans', sans-serif;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-muted);
        text-align: left;
    }

    @keyframes sk-appear {
        from { opacity: 0; transform: translateY(6px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes sk-grow {
        from { transform: scaleX(0); }
        to { transform: scaleX(1); }
    }

    .sk-verdict-anchor {
        position: relative;
        z-index: 2;
        margin-top: -40px;
        margin-left: 16px;
        margin-bottom: 16px;
        font-family: 'InstrumentSans', sans-serif;
    }

    .sk-verdict {
        position: relative;
        display: inline-flex;
        max-width: calc(100% - 16px);
        border-radius: 20px;
        padding: 20px 28px;
        color: var(--sk-panel);
        align-items: flex-end;
        justify-content: space-between;
        gap: 24px;
        flex-wrap: wrap;
        animation: sk-appear 400ms ease-out;
    }

    .sk-verdict-icon {
        position: absolute;
        top: 16px;
        right: 20px;
        color: var(--sk-panel);
        display: inline-flex;
    }

    .sk-verdict-main {
        padding-right: 40px;
    }

    .sk-verdict-name {
        margin: 0 0 8px 0;
        font-family: 'Bricolage', sans-serif;
        font-size: 56px;
        font-weight: 800;
        line-height: 1.0;
        color: var(--sk-panel);
    }

    .sk-verdict-example {
        margin: 0;
        font-size: 16px;
        font-weight: 400;
        line-height: 1.6;
        color: var(--sk-panel);
        max-width: 40ch;
    }

    .sk-verdict-metric {
        text-align: right;
        padding-top: 24px;
    }

    .sk-verdict-pct {
        font-family: 'Bricolage', sans-serif;
        font-size: 56px;
        font-weight: 800;
        line-height: 1.0;
        color: var(--sk-panel);
        font-variant-numeric: tabular-nums;
    }

    .sk-verdict-sub {
        margin-top: 8px;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-panel);
    }

    .sk-bars {
        display: flex;
        flex-direction: column;
        gap: 16px;
        margin: 0 0 16px 0;
    }

    .sk-bar-row {
        display: grid;
        grid-template-columns: 96px 1fr 56px;
        align-items: center;
        gap: 12px;
    }

    .sk-bar-label {
        font-size: 16px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-ink);
    }

    .sk-bar-track {
        width: 100%;
        height: 10px;
        border-radius: 999px;
        background-color: var(--sk-line);
        overflow: hidden;
    }

    .sk-bar-fill {
        height: 100%;
        border-radius: 999px;
        transform-origin: left;
        animation: sk-grow 400ms ease-out;
    }

    .sk-bar-pct {
        font-size: 14px;
        font-weight: 600;
        line-height: 1.4;
        color: var(--sk-ink);
        text-align: right;
        font-variant-numeric: tabular-nums;
    }

    .sk-tally-total {
        margin: 16px 0;
        font-size: 16px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-ink);
    }

    .sk-tally {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 16px;
        margin-bottom: 16px;
    }

    .sk-tally-chip {
        background-color: var(--sk-panel);
        border: 1px solid var(--sk-line);
        border-radius: 12px;
        padding: 16px;
    }

    .sk-tally-head {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.4;
        color: var(--sk-muted);
    }

    .sk-tally-num {
        margin-top: 8px;
        font-family: 'Bricolage', sans-serif;
        font-size: 28px;
        font-weight: 800;
        line-height: 1.1;
        color: var(--sk-ink);
        font-variant-numeric: tabular-nums;
    }

    @media (prefers-reduced-motion: reduce) {
        .sk-verdict,
        .sk-bar-fill {
            animation: none;
        }
    }

    @media (max-width: 768px) {
        .sk-mast {
            padding: 8px 0 16px 0;
            gap: 12px;
            margin-bottom: 24px;
        }
        .sk-mast-title {
            font-size: 28px;
        }
        .sk-section-gap {
            height: 24px;
        }
        .sk-empty {
            padding: 16px;
        }
        .sk-panel-item {
            padding: 16px;
        }
        .sk-note {
            padding: 16px;
        }
        .sk-verdict-anchor {
            margin-top: -24px;
            margin-left: 8px;
        }
        .sk-verdict {
            max-width: calc(100% - 8px);
            padding: 20px;
            flex-direction: column;
            align-items: flex-start;
            gap: 16px;
        }
        .sk-verdict-name,
        .sk-verdict-pct {
            font-size: 40px;
        }
        .sk-verdict-metric {
            text-align: left;
            padding-top: 0;
        }
        .sk-bar-row {
            grid-template-columns: 88px 1fr 52px;
            gap: 8px;
        }
        .sk-tally {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 8px;
        }
    }
    </style>
    """
)

render_sk(
    """
    <header class="sk-mast">
        <h1 class="sk-mast-title">Deteksi Jenis Sampah Cerdas</h1>
        <div class="sk-legend" aria-label="Legenda kelas sampah">
            <span class="sk-legend-item"><span class="sk-dot" style="background-color: var(--sk-recyclable);"></span>Recyclable</span>
            <span class="sk-legend-item"><span class="sk-dot" style="background-color: var(--sk-electronic);"></span>Electronic</span>
            <span class="sk-legend-item"><span class="sk-dot" style="background-color: var(--sk-organic);"></span>Organic</span>
        </div>
    </header>
    """
)

tab_periksa, tab_model, tab_cara = st.tabs(["Periksa", "Tentang model", "Cara pakai"])

with tab_periksa:
    mode = st.segmented_control(
        "Mode pemeriksaan",
        ["Satu objek", "Banyak objek"],
        default="Satu objek",
        selection_mode="single",
        required=True,
        label_visibility="collapsed",
    )
    if mode is None:
        mode = "Satu objek"

    if mode == "Banyak objek":
        c_n, c_thr = st.columns(2, gap="large")
        with c_n:
            n = st.slider("Ukuran grid (n × n petak)", 2, 5, 3)
        with c_thr:
            thr = st.slider("Batas minimal keyakinan", 0.50, 0.95, 0.70, 0.05)

    up_left, up_right = st.columns([5, 7], gap="large")
    with up_left:
        file = st.file_uploader(
            "Unggah foto sampah (JPG, PNG, WEBP)",
            type=["jpg", "jpeg", "png", "webp"],
        )
    with up_right:
        if file is None:
            render_sk(
                f"""
                <div class="sk-wrap">
                    <div class="sk-empty">
                        <span class="sk-empty-icon">{svg_icon("camera", 24)}</span>
                        <div>
                            <h2 class="sk-empty-title">Seret foto sampah ke sini, atau pilih dari perangkat</h2>
                            <p class="sk-empty-desc">JPG, PNG, WEBP. Satu foto dengan satu objek hasilnya terbaik.</p>
                        </div>
                    </div>
                </div>
                """
            )
        else:
            render_sk(
                '<p class="sk-upload-hint">Pilih mode di atas atau unggah foto lain di sebelah kiri untuk memeriksa ulang.</p>'
            )

    if file is not None:
        img = None
        try:
            img = det.prepare(Image.open(file))
        except Exception:
            render_sk(sk_note("Foto tidak bisa dibaca. Coba unggah ulang dalam format JPG atau PNG."))

        if img is not None:
            render_sk('<div class="sk-section-gap"></div>')
            model = get_model()
            with st.spinner("Memeriksa foto..."):
                if mode == "Satu objek":
                    result, label, conf, scores = det.classify_single(model, img)
                    result_alt = f"Hasil klasifikasi: {label}"
                else:
                    result, counts, rows = det.classify_grid(model, img, n=n, threshold=thr)
                    result_alt = "Hasil klasifikasi grid per petak"

            col_left, col_right = st.columns([5, 7], gap="large")
            with col_left:
                render_sk('<p class="sk-pair-label">Asli</p>')
                st.image(img, width="stretch", alt="Foto asli")
                if mode == "Satu objek":
                    bars_html = "".join(
                        f'<div class="sk-bar-row">'
                        f'<span class="sk-bar-label">{cls}</span>'
                        f'<div class="sk-bar-track"><div class="sk-bar-fill" style="width: {scores[cls] * 100:.1f}%; background-color: {CLASS_INFO[cls]["var"]};"></div></div>'
                        f'<span class="sk-bar-pct">{fmt_pct(scores[cls])}</span>'
                        f"</div>"
                        for cls in ("Recyclable", "Electronic", "Organic")
                    )
                    render_sk(
                        f"""
                        <div class="sk-wrap">
                            <h3 class="sk-sec-title">Peluang tiap kelas</h3>
                            <div class="sk-bars">
                                {bars_html}
                            </div>
                        </div>
                        """
                    )
                    if conf < 0.6:
                        render_sk(sk_note("Keyakinan rendah. Foto mungkin berisi lebih dari satu objek atau kurang jelas."))
                else:
                    render_sk(sk_note("Mode grid bersifat eksperimental. Hasil tiap petak bergantung pada letak objek di dalam foto."))

            with col_right:
                render_sk('<p class="sk-pair-label">Hasil</p>')
                st.image(result, width="stretch", alt=result_alt)
                if mode == "Satu objek":
                    info = CLASS_INFO[label]
                    safe_label = html.escape(label)
                    render_sk(
                        f"""
                        <div class="sk-verdict-anchor">
                            <div class="sk-verdict" style="background-color: {info["var"]};">
                                <span class="sk-verdict-icon">{svg_icon(info["icon"], 32)}</span>
                                <div class="sk-verdict-main">
                                    <h2 class="sk-verdict-name">{safe_label}</h2>
                                    <p class="sk-verdict-example">{html.escape(info["example"])}</p>
                                </div>
                                <div class="sk-verdict-metric">
                                    <div class="sk-verdict-pct">{fmt_pct(conf)}</div>
                                    <div class="sk-verdict-sub">keyakinan</div>
                                </div>
                            </div>
                        </div>
                        """
                    )
                else:
                    total = sum(counts.values())
                    tally_items = [
                        ("Recyclable", counts["Recyclable"], "var(--sk-recyclable)"),
                        ("Electronic", counts["Electronic"], "var(--sk-electronic)"),
                        ("Organic", counts["Organic"], "var(--sk-organic)"),
                        ("Tidak yakin", counts["Tidak yakin"], "var(--sk-unsure)"),
                    ]
                    tally_html = "".join(
                        f'<div class="sk-tally-chip">'
                        f'<div class="sk-tally-head"><span class="sk-dot" style="background-color: {dot_var};"></span><span>{html.escape(name)}</span></div>'
                        f'<div class="sk-tally-num">{val}</div>'
                        f"</div>"
                        for name, val, dot_var in tally_items
                    )
                    render_sk(
                        f"""
                        <div class="sk-wrap">
                            <p class="sk-tally-total">Total {total} petak</p>
                            <div class="sk-tally">
                                {tally_html}
                            </div>
                        </div>
                        """
                    )
                    with st.expander("Detail tiap petak"):
                        df_rows = pd.DataFrame(rows).rename(columns={"Confidence (%)": "Keyakinan (%)"})
                        st.dataframe(df_rows, width="stretch", hide_index=True)

with tab_model:
    render_sk(
        """
        <div class="sk-wrap">
            <h2 class="sk-sec-title">Tentang model</h2>
            <p class="sk-body">
                Aplikasi ini memakai model EfficientNetB0 dengan transfer learning untuk memilah foto sampah ke dalam tiga kelas. Model dilatih pada 26.527 foto dan meraih akurasi validasi 95,63%.
            </p>
            <div class="sk-panel-list">
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">
                        <span class="sk-dot" style="background-color: var(--sk-recyclable);"></span>
                        <span>Recyclable</span>
                    </div>
                    <p class="sk-body">Plastik, kertas, kardus, kaca, dan kaleng yang dapat didaur ulang.</p>
                </div>
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">
                        <span class="sk-dot" style="background-color: var(--sk-electronic);"></span>
                        <span>Electronic</span>
                    </div>
                    <p class="sk-body">Perangkat elektronik bekas, kabel, baterai, dan komponen listrik.</p>
                </div>
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">
                        <span class="sk-dot" style="background-color: var(--sk-organic);"></span>
                        <span>Organic</span>
                    </div>
                    <p class="sk-body">Sisa makanan, daun, dan bahan organik yang mudah terurai.</p>
                </div>
            </div>
        </div>
        """
    )

with tab_cara:
    render_sk(
        f"""
        <div class="sk-wrap">
            <h2 class="sk-sec-title">Cara pakai</h2>
            <div class="sk-panel-list">
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">1. Pilih mode pemeriksaan</div>
                    <p class="sk-body">Pilih Satu objek untuk foto dengan satu benda utama, atau Banyak objek untuk membagi foto menjadi beberapa petak.</p>
                </div>
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">2. Unggah foto sampah</div>
                    <p class="sk-body">Pada tab Periksa, pilih foto berformat JPG, PNG, atau WEBP dengan pencahayaan yang jelas.</p>
                </div>
                <div class="sk-panel-item">
                    <div class="sk-panel-item-head">3. Baca hasil pemilahan</div>
                    <p class="sk-body">Foto Hasil tampil lebih besar bersama kartu kelas dan keyakinan, sedangkan foto Asli dan peluang tiap kelas berada di sisi kiri.</p>
                </div>
            </div>
            <div class="sk-note" role="note">
                <span class="sk-note-icon">{svg_icon("info", 24)}</span>
                <p class="sk-note-text">Mode grid bersifat eksperimental. Foto dibagi rata menjadi petak n × n lalu diperiksa satu per satu, sehingga hasil bergantung pada letak objek di dalam tiap petak.</p>
            </div>
        </div>
        """
    )

render_sk(
    """
    <footer class="sk-foot">
        UAS Praktikum Visi Komputer
    </footer>
    """
)
