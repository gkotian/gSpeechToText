# ---- Variables ---------------------------------------------------------------


# ---- Targets -----------------------------------------------------------------

## Runs the application
run:
	uv run gspeech-to-text

.PHONY: run


# ---- Included files ----------------------------------------------------------

# Include 'extras.Makefile' to get additional convenience variables & targets.
# (The include statement is intentionally prefixed with a '-' so it doesn't
# throw an error if 'extras.Makefile' doesn't exist.)
-include ${HOME}/.config/gkotian/extras.Makefile
