// Bound the directed distance over entire faces, including their interiors.
// Partition each source triangle by convex neighbourhoods of target triangles.
// A box with half-width d/sqrt(3) fits inside a Euclidean ball of radius d.
// The Minkowski sum of a triangle and this box has facet normals from the box,
// the triangle, or a cross product of their edges. Clip by these support planes.
// Independently bound each removed polygon by its farthest vertex from *one*
// target triangle. Distance to that convex triangle is convex on the polygon.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>

using namespace std;
struct Point {
    double x, y, z;
    Point operator+(Point b) const { return {x + b.x, y + b.y, z + b.z}; }
    Point operator-(Point b) const { return {x - b.x, y - b.y, z - b.z}; }
    Point operator*(double k) const { return {k * x, k * y, k * z}; }
};
double dot(Point a, Point b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
Point cross(Point a, Point b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
double squared(Point a) { return dot(a, a); }
using Polygon = vector<Point>;
using Patch = vector<Polygon>;
struct Interval {
    Point axis;
    double lo, hi;
};

struct Triangle {
    array<Point, 3> p;
    Point normal;
    array<Interval, 13> bounds;
    void prepare() {
        normal = cross(p[1] - p[0], p[2] - p[0]);
        if (!(squared(normal) > 0))
            throw runtime_error("Degenerate triangle");
        int count = 0;
        auto add = [&](Point a) {
            double length = abs(a.x) + abs(a.y) + abs(a.z);
            if (length > 0)
                a = a * (1 / length);
            auto projections = {dot(p[0], a), dot(p[1], a), dot(p[2], a)};
            bounds[count++] = {a, min(projections), max(projections)};
        };
        array<Point, 3> axes = {Point{1, 0, 0}, Point{0, 1, 0}, Point{0, 0, 1}};
        for (auto axis : axes)
            add(axis);
        add(normal);
        for (int i = 0; i < 3; i++)
            for (auto axis : axes)
                add(cross(p[(i + 1) % 3] - p[i], axis));
    }

    double distance(Point q) const {
        bool inside = true;
        double best = squared(q - p[0]);
        for (int i = 0; i < 3; i++) {
            Point edge = p[(i + 1) % 3] - p[i], offset = q - p[i];
            inside &= dot(cross(edge, offset), normal) >= 0;
            double t = clamp(dot(offset, edge) / squared(edge), 0., 1.);
            best = min(best, squared(offset - edge * t));
        }
        if (inside)
            return abs(dot(q - p[0], normal)) / sqrt(squared(normal));
        return sqrt(best);
    }
};

// Retain the half-space n.p <= limit. Save each exterior fragment for
// subsequent target faces. Both halves share the same intersection points.
void clip(Polygon &poly, Patch &outside, Point n, double limit) {
    Polygon in, out;
    bool cut = false;
    Point a = poly.back();
    double da = dot(a, n) - limit;
    for (Point b : poly) {
        double db = dot(b, n) - limit;
        if ((da < 0 && db > 0) || (da > 0 && db < 0)) {
            Point hit = a + (b - a) * (da / (da - db));
            in.push_back(hit);
            out.push_back(hit);
        }
        if (db > 0)
            cut = true;
        if (db <= 0)
            in.push_back(b);
        if (db >= 0)
            out.push_back(b);
        a = b;
        da = db;
    }
    if (cut && out.size() >= 3)
        outside.push_back(move(out));
    poly = move(in);
}

void cover(const Polygon &poly, const Triangle &target, double limit, Patch &remaining,
           double &upper) {
    // Also certify a whole patch directly, including offsets close to
    // the limit that lie outside the inscribed box.
    double direct = 0;
    for (Point p : poly) {
        direct = max(direct, target.distance(p));
        if (direct > limit)
            break;
    }
    if (direct <= limit) {
        upper = max(upper, direct);
        return;
    }
    const double radius = limit / sqrt(3.);
    Polygon inside = poly;
    Patch outside;
    for (const auto &[axis, lo, hi] : target.bounds) {
        if (squared(axis) == 0)
            continue;
        clip(inside, outside, axis, hi + radius);
        if (inside.empty())
            break;
        clip(inside, outside, axis * (-1), -lo + radius);
        if (inside.empty())
            break;
    }
    if (inside.size() < 3) {
        remaining.push_back(poly);
        return;
    }
    double bound = 0;
    for (Point p : inside)
        bound = max(bound, target.distance(p));
    if (!(bound <= limit)) {
        remaining.push_back(poly);
        return;
    }
    upper = max(upper, bound);
    for (auto &fragment : outside)
        remaining.push_back(move(fragment));
}

vector<Triangle> read_mesh() {
    size_t count;
    if (!(cin >> count) || !count)
        throw runtime_error("Missing mesh");
    vector<Triangle> mesh(count);
    for (auto &t : mesh) {
        for (auto &p : t.p)
            if (!(cin >> p.x >> p.y >> p.z))
                throw runtime_error("Missing vertex");
        t.prepare();
    }
    return mesh;
}

bool near(const Triangle &a, const Triangle &b, double d) {
    for (int i = 0; i < 3; i++) {
        const auto &s = a.bounds[i], &t = b.bounds[i];
        if (s.lo > t.hi + d || t.lo > s.hi + d)
            return false;
    }
    return true;
}

bool check(const vector<Triangle> &from, const vector<Triangle> &to, double limit) {
    // Sorted X endpoints prune pairs far apart in the print frame.
    vector<const Triangle *> sorted;
    for (auto &t : to)
        sorted.push_back(&t);
    sort(sorted.begin(), sorted.end(),
         [](auto a, auto b) { return a->bounds[0].lo < b->bounds[0].lo; });
    double upper = 0;
    for (const auto &face : from) {
        Patch todo = {Polygon(face.p.begin(), face.p.end())};
        vector<const Triangle *> neighbours;
        for (auto t : sorted) {
            if (t->bounds[0].lo > face.bounds[0].hi + limit)
                break;
            if (near(face, *t, limit))
                neighbours.push_back(t);
        }
        // Try the closest matching orientation first to avoid fragmentation
        // at sharp corners. Sort by squared normalised dot product.
        auto score = [&](const Triangle *t) {
            double s = dot(face.normal, t->normal);
            return s * abs(s) / squared(t->normal);
        };
        sort(neighbours.begin(), neighbours.end(),
             [&](auto a, auto b) { return score(a) > score(b); });
        // Work up to the fixed limit so the reported bounds remain informative
        // for fillets with different triangulations of the same points.
        for (double fraction : {0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0}) {
            const double d = fraction * limit;
            for (auto t : neighbours) {
                Patch next;
                for (auto &poly : todo)
                    cover(poly, *t, d, next, upper);
                todo = move(next);
                if (todo.empty())
                    break;
            }
            if (todo.empty())
                break;
        }
        if (!todo.empty()) {
            Point worst{};
            double gap = -1;
            for (auto &poly : todo)
                for (Point p : poly) {
                    double best = 1e20;
                    for (auto &t : to)
                        best = min(best, t.distance(p));
                    if (best > gap) {
                        gap = best;
                        worst = p;
                    }
                }
            cout << "uncovered patch on face " << (&face - from.data()) << " near (" << worst.x
                 << ", " << worst.y << ", " << worst.z << ") mm, point distance " << gap << " mm\n";
            return false;
        }
    }
    cout << "maximum <= " << upper << " mm\n";
    return true;
}

int main() {
    double limit;
    if (!(cin >> limit) || !(limit > 0))
        return 2;
    auto reference = read_mesh(), candidate = read_mesh();
    cout << setprecision(10) << "R1 -> candidate: ";
    bool forward = check(reference, candidate, limit);
    cout << "candidate -> R1: ";
    bool reverse = check(candidate, reference, limit);
    return forward && reverse ? 0 : 1;
}
