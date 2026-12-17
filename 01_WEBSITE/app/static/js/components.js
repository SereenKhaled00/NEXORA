"use strict";

document.addEventListener("click", function (event) {
    const button = event.target.closest(
        "[data-nx-open-dialog]"
    );

    if (!button) {
        return;
    }

    const dialogId = button.dataset.nxOpenDialog;
    const dialog = document.getElementById(dialogId);

    if (
        dialog instanceof HTMLDialogElement &&
        !dialog.open
    ) {
        dialog.showModal();
    }
});