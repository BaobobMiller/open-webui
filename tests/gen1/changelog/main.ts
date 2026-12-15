// ============================================================================================== //
// Next Gen Edge-Capable AI — GEN 1                                                               //
//     Creator(s): Baobob Miller & ChatGPT                                                        //
// ============================================================================================== //
// main.ts                                           tests/gen1/changelog                         //
// (Rev. v1.0.0-alpha)                                                                            //
// Creation: (2026-12-15)                      Last Revision: (2026-12-15)                        //
// By: Baobob Miller & ChatGPT                 By: Baobob Miller & ChatGPT                        //
//                                                                                                //
// Description:                                                                                   //
//     Mount production components for browser regression.                                        //
// ============================================================================================== //

import { mount } from 'svelte';
import '../../../src/tailwind.css';
import '../../../src/app.css';
import Harness from './Harness.svelte';

mount(Harness, { target: document.getElementById('fixture')! });
