#ifndef READBACK_COMMON_H
#define READBACK_COMMON_H

#include <stdint.h>

#include "rtm_export.h"
#include "vulkan_render.h"

#ifdef __cplusplus
extern "C" {
#endif

/* Readback entry points exported to Python.  Declared in platform.h as well
   (that header is the historical home of the whole native API). */
RTM_EXPORT int Vulkan_GetReadbackSize(int *w, int *h);
RTM_EXPORT int Vulkan_RequestReadback(void);
RTM_EXPORT int SaveScreenshot(const char *path);
RTM_EXPORT int SaveScreenshotRaw(unsigned char *out, int out_cap, int *out_size);
RTM_EXPORT int SaveScreenshotRawBGRA(unsigned char *out, int out_cap, int *out_size);
RTM_EXPORT int SaveScreenshotSlotBGRA(int slot, unsigned char *out, int out_cap,
                                      int *out_size);

/* Called by the renderer from inside the frame's command buffer. */
int Platform_RecordReadbackCopy(VkCommandBuffer cmd, uint32_t img_idx,
                                uint32_t frame_idx);

/* Frees the staging ring; must run before the command pool is destroyed. */
void Readback_Shutdown(void);

#ifdef __cplusplus
}
#endif

#endif /* READBACK_COMMON_H */
