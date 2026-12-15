// ============================================================================================== //
// Next Gen Edge-Capable AI — GEN 1                                                               //
//     Creator(s): Baobob Miller & ChatGPT                                                        //
// ============================================================================================== //
// modalPresentation.ts                              src/lib/utils                                //
// (Rev. v1.0.0-alpha)                                                                            //
// Creation: (2026-12-15)                      Last Revision: (2026-12-15)                        //
// By: Baobob Miller & ChatGPT                 By: Baobob Miller & ChatGPT                        //
//                                                                                                //
// Description:                                                                                   //
//     Coordinate native top-layer dialogs with existing modal focus traps.                       //
// ============================================================================================== //

import { writable } from 'svelte/store';

// A native dialog is above ordinary body-portaled overlays.
export const activeNativeDialog = writable<HTMLDialogElement | null>(null);
