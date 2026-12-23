// Lesiones en cerebros ya evolucionados. Solo evaluación.
// lesion pred  pred.txt params.cfg semilla G1 G2 G3 D1 D2   (G = presas agrupadas, D = dispersas)
//   una línea por variante: variante;conexiones apagadas;avance a ciegas en 100 pasos;vivas con G1 G2 G3 D1 D2 (10 partidas)
//   y una línea "lado": pérdidas; fracción al lado de giro mayoritario; fracción hacia el lado donde vio la última presa
// lesion presa presa.txt pred.txt params.cfg
//   una línea por variante (intacta, sin_companeras, sin_depredador): densidad final sola (20 partidas) y vivas contra el depredador (10 partidas)
// La lesión que endereza se elige con partidas 7000+ y sin mirar la ventaja de agruparse; todo lo que se imprime usa 5000+.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <random>
#include <sstream>
#include <string>
#include <vector>
#include "params.hpp"
#include "world.hpp"
static bool load(const char* f, Genome& g) {
    std::ifstream in(f); if (!in) return false;
    std::string a, b, c; std::getline(in, a); std::getline(in, b); std::getline(in, c);
    std::istringstream s1(a), s2(b), s3(c); float w; int o;
    for (int i = 0; i < NG; i++) s1 >> g.b[i];
    while (s2 >> w) g.w.push_back(w);
    while (s3 >> o) g.on.push_back((uint8_t)o);
    return !g.w.empty() && g.w.size() == g.on.size();
}
static Params P;
static double wrap(double d) { const double L = P.world; return d > L / 2 ? d - L : d < -L / 2 ? d + L : d; }
static double angd(double a) { return std::remainder(a, 2 * M_PI); }
static const Agent* predador(const World& w) { for (auto& a : w.agents) if (a.kind == PRED) return &a; return nullptr; }
// presa visible más cercana: devuelve si hay alguna y su ángulo relativo
static bool ve(const World& w, const Agent& z, double* ang = nullptr) {
    const double ch = cos(z.g.b[G_VANGLE]), vr = z.g.b[G_VRANGE]; double best = 1e9;
    for (auto& a : w.agents) if (a.kind == PREY) {
        const double x = wrap(a.x - z.x), y = wrap(a.y - z.y), s = sqrt(x * x + y * y);
        if (s <= vr && x * z.hx + y * z.hy >= ch * s && s < best) { best = s; if (ang) *ang = angd(atan2(y, x) - z.h); }
    }
    return best < 1e9;
}
static double vivas(const Genome& q, const Genome& d, int s0, int R, int recta = 0) {
    double S = 0;
    for (int r = 0; r < R; r++) { P.seed = s0 + r; P.pred_search = recta; World w(P); w.set_genomes(q, d); for (int t = 0; t < 2000 && w.count(PREY); t++) w.step(); S += w.count(PREY); }
    P.pred_search = 0; return S / R;
}
// avance neto en 100 pasos con la vista apagada desde la primera pérdida de contacto tras alguna captura
static double ciego(const Genome& q, const Genome& d, int s0, int R, int recta = 0) {
    double S = 0; int n = 0;
    for (int r = 0; r < R; r++) {
        P.seed = s0 + r; P.pred_search = recta; World w(P); w.set_genomes(q, d); bool vio = false; int k = -1; double ux = 0, uy = 0, px = 0, py = 0;
        for (int t = 0; t < 2000 && k < 100; t++) {
            w.step(); const Agent* z = predador(w);
            if (k >= 0) { ux += wrap(z->x - px); uy += wrap(z->y - py); k++; }
            px = z->x; py = z->y; if (!w.count(PREY)) break;
            if (k < 0) { const bool v = ve(w, *z); if (vio && !v && w.cnt.kills > 0) { k = 0; for (auto& a : w.agents) if (a.kind == PRED) a.g.b[G_VRANGE] = 0; } vio = v; }
        }
        if (k == 100) { S += sqrt(ux * ux + uy * uy); n++; }
    }
    P.pred_search = 0; return n ? S / n : -1;
}
int main(int c, char** v) {
    if (c < 5) return 2;
    std::string e;
    if (!strcmp(v[1], "presa")) {
        Genome q, d; if (!load(v[2], q) || !load(v[3], d) || !load_params(P, v[4], &e)) return 2;
        for (int k = 0; k < 3; k++) {
            Genome g = q;
            if (k) for (int i = 0; i < rn::NS; i++) { const int in = 1 + i + (k == 2 ? rn::NS : 0); for (int h = 0; h < rn::NH; h++) g.on[rn::W_IH + in * rn::NH + h] = 0; g.on[rn::W_IO + in] = 0; }
            const int ip = P.init_pred; double D = 0; int m = 0;
            for (int r = 0; r < 20; r++) { P.seed = 5000 + r; P.init_pred = 0; World w(P); w.set_genomes(g, d);
                for (int t = 0; t < 2000; t++) { w.step(); if (t >= 1800 && (t % 20 == 0 || t == 1999)) { double u = 0; int A = 0; for (auto& a : w.agents) { A++; for (auto& b : w.agents) if (&a != &b) { const double x = wrap(a.x - b.x), y = wrap(a.y - b.y); u += x * x + y * y < 900; } } D += u / A; m++; } } }
            P.init_pred = ip; const int rs = P.pred_search; const double s = vivas(g, d, 5000, 10, rs); P.pred_search = rs;
            printf("%s;%.3f;%.2f\n", k == 0 ? "intacta" : k == 1 ? "sin_companeras" : "sin_depredador", D / m, s);
        }
        return 0;
    }
    Genome d, X[5]; if (!load(v[2], d) || !load_params(P, v[3], &e)) return 2;
    for (int i = 0; i < 5; i++) if (!load(v[5 + i], X[i])) return 2;
    std::mt19937 rng(atoi(v[4]));
    auto disp = [&](const Genome& g) { return (vivas(X[3], g, 7000, 5) + vivas(X[4], g, 7000, 5)) / 2; };
    auto sale = [&](const char* n, const Genome& g, const std::string& s, int recta = 0) {
        printf("%s;%s;%.1f", n, s.c_str(), ciego(X[0], g, 5000, 10, recta)); for (auto& q : X) printf(";%.2f", vivas(q, g, 5000, 10, recta)); printf("\n"); };
    sale("intacto", d, ""); sale("recta", d, "", 1);
    { Genome g = d; for (int i = 0; i < nn::NH * nn::NH; i++) g.on[nn::W_HH + i] = 0; sale("sin_memoria", g, ""); }
    const double base = disp(d), b0 = ciego(X[0], d, 7000, 5);
    Genome g = d; std::string quita; bool ok = false; std::vector<int> ctl;
    for (int paso = 0; paso < 3 && !ok; paso++) {
        std::vector<std::pair<double, int>> z;
        for (int i = 0; i < (int)g.on.size(); i++) if (g.on[i]) { g.on[i] = 0; const double n = ciego(X[0], g, 7000, 5); g.on[i] = 1; z.push_back({n, i}); if (!paso && n >= 0 && n < 100 && fabs(n - b0) >= 1) ctl.push_back(i); }
        std::sort(z.rbegin(), z.rend()); bool puso = false;
        for (int k = 0; k < std::min(10, (int)z.size()) && !puso; k++) { g.on[z[k].second] = 0; if (disp(g) <= base + 1) { puso = true; quita += (paso ? "+" : "") + std::to_string(z[k].second); ok = z[k].first >= 200; } else g.on[z[k].second] = 1; }
        if (!puso) break;
    }
    sale(ok ? "endereza" : "no_endereza", g, quita);
    std::shuffle(ctl.begin(), ctl.end(), rng); int n = 0;
    for (int i : ctl) { if (n == 3) break; Genome h = d; h.on[i] = 0; if (disp(h) > base + 1) continue; n++; sale("control", h, std::to_string(i)); }
    long N = 0, iz = 0, hacia = 0;
    for (int r = 0; r < 10; r++) {
        P.seed = 5000 + r; World w(P); w.set_genomes(X[0], d); double lado = 0, giro = 0, h0 = 0; int k = -1;
        for (int t = 0; t < 2000 && w.count(PREY); t++) {
            w.step(); const Agent* a = predador(w); double an = 0; const bool s = ve(w, *a, &an);
            if (k >= 0) { giro += angd(a->h - h0); k++; if (s || k == 10) { if (giro != 0) { N++; iz += giro > 0; hacia += giro * lado > 0; } k = -2; } }
            if (s) { lado = an; k = -1; } else if (k == -1 && lado != 0) { k = 0; giro = 0; }
            h0 = a->h;
        }
    }
    printf("lado;%ld;%.3f;%.3f\n", N, N ? std::max(iz, N - iz) / (double)N : 0, N ? hacia / (double)N : 0);
}
