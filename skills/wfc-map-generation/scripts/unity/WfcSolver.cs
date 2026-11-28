// Wave Function Collapse (WFC) core solver in C# (Unity-ready).
// Uses ulong bitmasks (up to 64 modules) and the same Park-Miller LCG as wfc.gd / wfc.py.
// Draw results with Unity Tilemap.SetTile (RuleTile for road edges) + Y-sorted prefabs.

using System;
using System.Collections.Generic;

namespace WfcMapGeneration
{
    public sealed class WfcModule
    {
        public string Kind { get; init; } = "";
        public string[] Sockets { get; init; } = new string[4]; // N, E, S, W
        public double Weight { get; init; } = 1.0;
    }

    public sealed class WfcSolver
    {
        public static readonly (int dx, int dy)[] Dirs =
        {
            (0, -1), // N
            (1, 0),  // E
            (0, 1),  // S
            (-1, 0), // W
        };

        public int Width { get; private set; }
        public int Height { get; private set; }
        public IReadOnlyList<WfcModule> Modules { get; private set; } = Array.Empty<WfcModule>();
        public ulong[] Domain { get; private set; } = Array.Empty<ulong>();
        public double[][] Weights { get; private set; } = Array.Empty<double[]>();
        public int[] Result { get; private set; } = Array.Empty<int>();
        public List<(int cell, int module)> Steps { get; } = new();
        public double Noise { get; set; } = 0.05;

        private readonly HashSet<string> _fits = new();
        private ulong[][] _allowed = Array.Empty<ulong[]>();
        private double[] _entropy = Array.Empty<double>();
        private byte[] _touched = Array.Empty<byte>();
        private long _state = 1;

        public void Setup(int w, int h, IReadOnlyList<WfcModule> mods, IEnumerable<(string a, string b)> fitPairs, int seed)
        {
            if (mods.Count > 64)
                throw new ArgumentException("WfcSolver supports up to 64 modules in a ulong bitmask.");

            Width = w;
            Height = h;
            Modules = mods;
            _fits.Clear();
            foreach (var (a, b) in fitPairs)
            {
                _fits.Add($"{a} {b}");
                _fits.Add($"{b} {a}");
            }

            int n = mods.Count;
            _allowed = new ulong[4][];
            for (int d = 0; d < 4; d++)
            {
                int opp = (d + 2) % 4;
                _allowed[d] = new ulong[n];
                for (int a = 0; a < n; a++)
                {
                    ulong mask = 0;
                    for (int b = 0; b < n; b++)
                    {
                        if (_fits.Contains($"{mods[a].Sockets[d]} {mods[b].Sockets[opp]}"))
                            mask |= 1UL << b;
                    }
                    _allowed[d][a] = mask;
                }
            }

            int total = w * h;
            ulong fullMask = n == 64 ? ulong.MaxValue : (1UL << n) - 1UL;
            Domain = new ulong[total];
            Weights = new double[total][];
            Result = new int[total];
            _entropy = new double[total];
            _touched = new byte[total];
            Steps.Clear();

            for (int c = 0; c < total; c++)
            {
                Domain[c] = fullMask;
                Result[c] = -1;
                _entropy[c] = -1.0;
                Weights[c] = new double[n];
                for (int m = 0; m < n; m++)
                    Weights[c][m] = mods[m].Weight;
            }

            long mod = ((long)seed % 2147483646L + 2147483646L) % 2147483646L;
            _state = mod + 1L;
        }

        public double Rand()
        {
            _state = (_state * 48271L) % 2147483647L;
            return _state / 2147483647.0;
        }

        public void Ban(int cell, int module)
        {
            Domain[cell] &= ~(1UL << module);
            _entropy[cell] = -1.0;
        }

        public void BanEdges(string edgeSocket)
        {
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    for (int d = 0; d < 4; d++)
                    {
                        int qx = x + Dirs[d].dx;
                        int qy = y + Dirs[d].dy;
                        if (qx >= 0 && qy >= 0 && qx < Width && qy < Height)
                            continue;
                        for (int m = 0; m < Modules.Count; m++)
                        {
                            if (!_fits.Contains($"{Modules[m].Sockets[d]} {edgeSocket}"))
                                Ban(y * Width + x, m);
                        }
                    }
                }
            }
        }

        public bool Propagate(Stack<int> stack)
        {
            int nMods = Modules.Count;
            while (stack.Count > 0)
            {
                int c = stack.Pop();
                int px = c % Width;
                int py = c / Width;
                ulong domC = Domain[c];
                for (int d = 0; d < 4; d++)
                {
                    int qx = px + Dirs[d].dx;
                    int qy = py + Dirs[d].dy;
                    if (qx < 0 || qy < 0 || qx >= Width || qy >= Height)
                        continue;
                    ulong ok = 0;
                    for (int a = 0; a < nMods; a++)
                    {
                        if ((domC & (1UL << a)) != 0)
                            ok |= _allowed[d][a];
                    }
                    int nb = qy * Width + qx;
                    ulong keep = Domain[nb] & ok;
                    if (keep == 0)
                        return false;
                    if (keep != Domain[nb])
                    {
                        Domain[nb] = keep;
                        _entropy[nb] = -1.0;
                        stack.Push(nb);
                    }
                }
            }
            return true;
        }

        public bool PropagateAll()
        {
            var stack = new Stack<int>(Width * Height);
            for (int c = 0; c < Width * Height; c++)
                stack.Push(c);
            return Propagate(stack);
        }

        public double Entropy(int cell)
        {
            if (_entropy[cell] < 0.0)
            {
                double total = 0.0, acc = 0.0;
                ulong dom = Domain[cell];
                double[] ws = Weights[cell];
                for (int m = 0; m < Modules.Count; m++)
                {
                    if ((dom & (1UL << m)) != 0)
                    {
                        double w = ws[m];
                        total += w;
                        acc += w * Math.Log(w);
                    }
                }
                _entropy[cell] = Math.Max(0.0, Math.Log(total) - acc / total);
            }
            return _entropy[cell];
        }

        public int PickCell()
        {
            int best = -1;
            double bestKey = double.PositiveInfinity;
            for (int pass = 0; pass < 2; pass++)
            {
                bool frontierOnly = pass == 0;
                for (int c = 0; c < Width * Height; c++)
                {
                    if (Result[c] >= 0 || (frontierOnly && _touched[c] == 0))
                        continue;
                    double key = Entropy(c) + Rand() * Noise;
                    if (key < bestKey)
                    {
                        bestKey = key;
                        best = c;
                    }
                }
                if (best >= 0)
                    return best;
            }
            return -1;
        }

        public bool Collapse(int cell, int forced = -1)
        {
            int m = forced;
            if (m < 0)
            {
                double total = 0.0;
                ulong dom = Domain[cell];
                double[] ws = Weights[cell];
                for (int i = 0; i < Modules.Count; i++)
                {
                    if ((dom & (1UL << i)) != 0)
                        total += ws[i];
                }
                double r = Rand() * total;
                for (int i = 0; i < Modules.Count; i++)
                {
                    if ((dom & (1UL << i)) != 0)
                    {
                        m = i;
                        r -= ws[i];
                        if (r < 0.0)
                            break;
                    }
                }
            }

            Domain[cell] = 1UL << m;
            _entropy[cell] = 0.0;
            Result[cell] = m;
            Steps.Add((cell, m));

            int px = cell % Width;
            int py = cell / Width;
            for (int dy = -1; dy <= 1; dy++)
            {
                for (int dx = -1; dx <= 1; dx++)
                {
                    int qx = px + dx;
                    int qy = py + dy;
                    if (qx >= 0 && qy >= 0 && qx < Width && qy < Height)
                        _touched[qy * Width + qx] = 1;
                }
            }

            var stack = new Stack<int>();
            stack.Push(cell);
            return Propagate(stack);
        }

        public bool Run(int start, int startModule = -1)
        {
            if (!Collapse(start, startModule))
                return false;
            while (true)
            {
                int c = PickCell();
                if (c < 0)
                    return true;
                if (!Collapse(c))
                    return false;
            }
        }
    }
}
