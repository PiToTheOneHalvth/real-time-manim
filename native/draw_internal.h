#ifndef RTM_DRAW_INTERNAL_H
#define RTM_DRAW_INTERNAL_H

/*
 * Emit one line strip through the shared strip pool (draw_line.c).
 *
 * Not part of the public ABI: the batched circle-run emitter (draw_state.c)
 * reuses it so a run of rings goes through exactly the same strip path as the
 * Python per-strip calls do, including the MAX_STRIP_POINTS split.
 */
void AddLineStripImpl(
    const float *points, const float *alphas, int num_points,
    float width, int exact_width,
    int r, int g, int b, float alpha);

#endif
