// The engine's own arithmetic, for tools/engine/numbers.json. It is only needed to make that file again:
//
//     g++ -fpermissive -w -I <xray-monolith>/src/xrCore engine_check.cpp -o engine_check
//     python make_numbers.py ./engine_check
//
// The matrices and vectors are the engine's: _vector3d.h and _matrix.h are included from a checkout of
// github.com/themrdemonized/xray-monolith and none of them is copied here. What this file does with them
// follows CAnimatorCamEffector::ProcessCam and CActorCameraManager (xrGame/ActorEffector.cpp),
// CCameraManager (xrEngine/CameraManager.cpp) and hud_to_world_dir (xrEngine/device.h).
#include <algorithm>
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>
#include <type_traits>

// what the headers expect to find
#define IC inline
#define ICF inline
#define VERIFY(x)
#define VERIFY2(x, y)
#define __forceinline inline
#define __declspec(x)
#define XRCORE_API
typedef float f32; typedef double f64; typedef uint32_t u32; typedef int32_t s32; typedef uint8_t u8; typedef int8_t s8;
typedef uint16_t u16; typedef int16_t s16; typedef uint64_t u64; typedef int BOOL;
#define TRUE 1
#define FALSE 0
#define flt_max FLT_MAX
#define flt_zero 0.f
#define _copysign copysign
#define EPS_S 0.0000001f
#define EPS 0.0000100f
#define EPS_L 0.0010000f
#define PI 3.1415926535897932384626433832795f
#define PI_MUL_2 6.2831853071795864769252867665590f
#define PI_DIV_2 1.5707963267948966192313216916398f
#define type_epsilon(T) std::numeric_limits<T>::epsilon()
#define type_max(T) std::numeric_limits<T>::max()
#define type_min(T) -std::numeric_limits<T>::max()
struct CRandom { float randF() { return 0; } float randF(float) { return 0; } float randF(float, float) { return 0; } float randFs(float) { return 0; } float randFs(float, float) { return 0; } };
static CRandom Random;
template <class T> T _abs(T x) { return std::fabs(x); }
template <class T> T _sqrt(T x) { return std::sqrt(x); }
template <class T> T _sin(T x) { return std::sin(x); }
template <class T> T _cos(T x) { return std::cos(x); }
template <class T> T _min(T a, T b) { return a < b ? a : b; }
template <class T> T _max(T a, T b) { return a > b ? a : b; }
template <class T> T _sqr(T a) { return a * a; }
template <class T> void clamp(T& v, T a, T b) { v = v < a ? a : v > b ? b : v; }
template <class T> bool fsimilar(T a, T b, T e = EPS) { return std::fabs(a - b) < e; }
template <class T> bool fis_zero(T a, T e = EPS_S) { return std::fabs(a) < e; }
template <class T> T deg2rad(T v) { return v * PI / 180; }
template <class T> T rad2deg(T v) { return v * 180 / PI; }
inline bool _valid(float) { return true; }
inline bool _valid(double) { return true; }
template <class T> struct _quaternion;
struct Dev
{
	unsigned dwTimeDelta = 1;
	template <class V> V& hud_to_world(V& v) { return v; }
	template <class V> V& hud_to_world_dir(V& v) { return v; }
	template <class V> V& world_to_hud(V& v) { return v; }
	template <class V> V& world_to_hud_dir(V& v) { return v; }
	template <class V> V& cam_to_world(V& v) { return v; }
	struct M { template <class V> void transform_dir(V&) {} template <class V> void transform_tiny(V&) {} template <class V> void transform(V&) {} } mView, mInvView, mFullTransform, mProject;
};
static Dev Device;
#include "_vector3d.h"
#include "_vector2.h"
#include "_vector4.h"
#include "_matrix.h"

struct Info { Fvector p, d, n, r; };

static void process(Info& info, const Fmatrix& xform, float power)
{
	Fmatrix m = xform;
	if (power != 1.f)
	{
		m.mul(power);
		m.m[0][0] = m.m[1][1] = m.m[2][2] = 1.f;
	}
	Fmatrix Mdef;
	Mdef.identity();
	Mdef.j = info.n;
	Mdef.k = info.d;
	Mdef.i.crossproduct(info.n, info.d);
	Mdef.c = info.p;
	m.mulA_43(Mdef);
	info.d = m.k;
	info.n = m.j;
	info.p = m.c;
}

static void normalize(Info& c)
{
	c.d.normalize();
	c.n.normalize();
	c.r.crossproduct(c.n, c.d);
	c.n.crossproduct(c.d, c.r);
}

// In: the aim's pitch, the two fields of view in degrees, then five times heading, pitch, bank, strength
// and 1 if the gun goes along. Out: the view's direction and up, the gun's, and where the gun is drawn.
int main()
{
	float pitch, world, hud;
	while (scanf("%f %f %f", &pitch, &world, &hud) == 3)
	{
		Info v;
		v.p.set(0, 0, 0);
		v.d.setHP(0, pitch);
		v.n.set(0, cosf(pitch), -sinf(pitch));
		v.r.crossproduct(v.n, v.d);
		Info g = v;
		for (int i = 0; i < 5; i++)
		{
			float h, p, b, power;
			int gun;
			if (scanf("%f %f %f %f %d", &h, &p, &b, &power, &gun) != 5)
				return 1;
			Fmatrix x;
			x.setXYZi(p, h, b);
			const Info was = v;
			process(v, x, power);
			if (gun)
			{
				Fvector t;
				t.sub(v.d, was.d);
				g.d.add(t);
				t.sub(v.n, was.n);
				g.n.add(t);
			}
		}
		normalize(v);
		normalize(g);

		Fmatrix view, inv_view, proj, inv_proj, proj_hud;
		view.build_camera_dir(v.p, v.d, v.n);
		inv_view.invert(view);
		const float aspect = 9.f / 16.f, far_plane = 400.f;
		proj.build_projection(deg2rad(world), aspect, 0.2f, far_plane);
		inv_proj.invert(proj);
		proj_hud.build_projection(deg2rad(hud), aspect, 0.005f, far_plane);
		Fvector s = g.d;
		view.transform_dir(s);
		proj_hud.transform_dir(s);
		inv_proj.transform_dir(s);
		inv_view.transform_dir(s);
		s.normalize();
		const Fvector* out[] = { &v.d, &v.n, &g.d, &g.n, &s };
		for (const Fvector* o : out)
			printf("%.6f %.6f %.6f ", o->x, o->y, o->z);
		printf("\n");
	}
}
