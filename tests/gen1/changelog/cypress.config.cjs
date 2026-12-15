// ============================================================================================== //
// Next Gen Edge-Capable AI — GEN 1                                                               //
//     Creator(s): Baobob Miller & ChatGPT                                                        //
// ============================================================================================== //
// cypress.config.cjs                                tests/gen1/changelog                         //
// (Rev. v1.0.0-alpha)                                                                            //
// Creation: (2026-12-15)                      Last Revision: (2026-12-15)                        //
// By: Baobob Miller & ChatGPT                 By: Baobob Miller & ChatGPT                        //
//                                                                                                //
// Description:                                                                                   //
//     Run release-notes interaction tests in Chrome.                                             //
// ============================================================================================== //

module.exports = {
  video: false,
  screenshotsFolder: 'gen1-telemetry/changelog-screenshots',
  e2e: {
    baseUrl: 'http://127.0.0.1:4177',
    specPattern: 'tests/gen1/changelog/releaseNotes.cy.js',
    supportFile: false,
    defaultCommandTimeout: 15000
  }
};
