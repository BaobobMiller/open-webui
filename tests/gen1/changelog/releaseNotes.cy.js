// ============================================================================================== //
// Next Gen Edge-Capable AI — GEN 1                                                               //
//     Creator(s): Baobob Miller & ChatGPT                                                        //
// ============================================================================================== //
// releaseNotes.cy.js                                tests/gen1/changelog                         //
// (Rev. v1.0.0-alpha)                                                                            //
// Creation: (2026-12-15)                      Last Revision: (2026-12-15)                        //
// By: Baobob Miller & ChatGPT                 By: Baobob Miller & ChatGPT                        //
//                                                                                                //
// Description:                                                                                   //
//     Verify actual release-notes actions and top-layer modal lifecycle.                         //
// ============================================================================================== //

const fixture = '/tests/gen1/changelog/index.html';
const dialog = 'dialog[data-bao-release-notes][open]';
const version = '0.14.0+gen1.regression';
const changelog = {
  [version]: { date: '2026-12-15', changed: [{ raw: '<strong>GEN 1 regression release notes</strong>' }] },
  '0.14.0': { date: '2026-12-07', added: [{ raw: 'Original upstream history' }] }
};
function expectNotes() {
  cy.get(dialog).should('be.visible').and('contain.text', 'GEN 1 regression release notes')
    .and('contain.text', 'Original upstream history');
  cy.wait(600);
  cy.get(dialog).should('be.visible');
}
describe('release notes visibility and dismissal', () => {
  beforeEach(() => {
    cy.intercept('GET', '/api/changelog', { statusCode: 200, body: changelog, delay: 250 }).as('notes');
    cy.intercept('POST', '/api/v1/users/user/settings/update', { statusCode: 200, body: { ui: { version } } }).as('ack');
  });
  it('stays visible after startup and acknowledges only intentional dismissal', () => {
    cy.visit(fixture + '?startup=1');
    cy.get(dialog).should('be.visible');
    cy.wait('@notes');
    expectNotes();
    cy.get('@ack.all').should('have.length', 0);
    cy.get(dialog).find('button[aria-label="Close"]').click();
    cy.wait('@ack').its('request.body.ui.version').should('eq', version);
    cy.get(dialog).should('not.exist');
  });
  it('both shared version actions open notes over settings; dismissal returns control and reopening works', () => {
    cy.visit(fixture);
    cy.get('[data-testid="open-settings"]').click();
    cy.get('[data-testid="personal-about"] button.bao-version-action').click();
    expectNotes();
    cy.get(dialog).find('button[aria-label="Close"]').click();
    cy.get(dialog).should('not.exist');
    cy.get('[data-testid="admin-general"] button.bao-version-action').click();
    expectNotes();
    cy.get(dialog).trigger('keydown', { key: 'Escape', bubbles: true, cancelable: true });
    cy.get(dialog).should('not.exist');
    cy.contains('button', 'Close settings fixture').click();
    cy.get('[data-testid="open-settings"]').should('be.visible');
    cy.document().its('body.style.overflow').should('eq', '');
  });
  it('does not auto-open an acknowledged version or when disabled; manual access remains available', () => {
    cy.visit(fixture + '?startup=1&seen=1');
    cy.get('[data-testid="open-settings"]').should('be.visible');
    cy.get(dialog).should('not.exist');
    cy.visit(fixture + '?startup=1&disabled=1');
    cy.get('[data-testid="open-settings"]').click();
    cy.get('[data-testid="admin-general"] button.bao-version-action').click();
    expectNotes();
    cy.get(dialog).find('button[aria-label="Close"]').click();
    cy.get(dialog).should('not.exist');
  });
  it('provides a retry when the endpoint fails, without closing the viewer', () => {
    cy.intercept('GET', '/api/changelog', { statusCode: 503, body: { detail: 'Unavailable' }, times: 1 }).as('failedNotes');
    cy.visit(fixture + '?startup=1');
    cy.wait('@failedNotes');
    cy.get(dialog).should('contain.text', 'Could not load release notes.');
    cy.intercept('GET', '/api/changelog', { statusCode: 200, body: changelog }).as('retried');
    cy.get(dialog).contains('button', 'Retry').click();
    cy.wait('@retried');
    expectNotes();
  });
});
