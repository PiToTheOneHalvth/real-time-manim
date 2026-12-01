#ifndef DRAW_STATE_H
#define DRAW_STATE_H

#ifdef __cplusplus
extern "C" {
#endif

/* Submit every queued primitive and present one frame.  Called by the platform
   tick once it has handled resize/close. */
void DrawState_Render(void);

#ifdef __cplusplus
}
#endif

#endif /* DRAW_STATE_H */
