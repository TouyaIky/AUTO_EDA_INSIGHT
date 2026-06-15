/* =========================================================
   LANDING PAGE — SMART AUTO SCROLL (REVISI 41)
   Satu klik langsung membawa pengguna ke AREA UTAMA di bawah
   Hero Section — bagian yang berisi Informasi Proyek, Mata Kuliah,
   Tim Pengembang, dan tombol "Masuk Dashboard" — tanpa perlu scroll
   panjang secara manual. Posisi akhir scroll diletakkan dekat tombol
   Enter Dashboard agar mudah ditemukan. Klik lagi saat sudah di bawah
   akan kembali ke atas (Hero).
   ========================================================= */
(function () {
    "use strict";

    function ready(fn) {
        if (document.readyState !== "loading") fn();
        else document.addEventListener("DOMContentLoaded", fn);
    }

    ready(function () {
        var indicator = document.querySelector(".scroll-indicator");
        if (!indicator) return;

        /* Area utama: mulai dari blok "Kelompok Kami" (informasi proyek,
           mata kuliah, tim) sampai tombol Enter Dashboard. */
        function mainSection() {
            return document.getElementById("section-kelompok") ||
                   document.querySelector(".section-title");
        }
        function enterButton() {
            return document.querySelector(".hero-buttons");
        }

        function nearBottom() {
            var scrolled = window.scrollY || document.documentElement.scrollTop || 0;
            var docH = document.documentElement.scrollHeight - window.innerHeight;
            return docH > 0 && scrolled / docH > 0.82;
        }

        indicator.addEventListener("click", function (e) {
            e.preventDefault();

            // Sudah di bagian bawah → kembali ke Hero (atas).
            if (nearBottom()) {
                window.scrollTo({ top: 0, behavior: "smooth" });
                return;
            }

            // Smooth scroll LANGSUNG ke area utama. Tombol Enter Dashboard
            // ditempatkan dekat akhir scroll (block:"center") sehingga area
            // informasi utama + tombol terlihat sekaligus.
            var enter = enterButton();
            var main = mainSection();
            var target = enter || main;
            if (target && typeof target.scrollIntoView === "function") {
                target.scrollIntoView({
                    behavior: "smooth",
                    block: enter ? "center" : "start"
                });
            }
        });

        /* Sembunyikan indikator saat sudah mendekati bagian bawah halaman
           agar tidak membingungkan, tampilkan lagi saat di atas. */
        function toggleIndicator() {
            var scrolled = (window.scrollY || document.documentElement.scrollTop || 0);
            var docH = document.documentElement.scrollHeight - window.innerHeight;
            var atBottom = docH > 0 && scrolled / docH > 0.92;
            indicator.style.opacity = atBottom ? "0" : "";
            indicator.style.pointerEvents = atBottom ? "none" : "";
        }
        window.addEventListener("scroll", toggleIndicator, { passive: true });
        toggleIndicator();
    });
})();
