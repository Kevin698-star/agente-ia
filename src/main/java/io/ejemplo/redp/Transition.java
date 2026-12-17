package io.ejemplo.redp;

import java.util.Objects;

public class Transition {
    private final String name;

    public Transition(String name) {
        this.name = Objects.requireNonNull(name, "name");
    }

    public String getName() {
        return name;
    }

    public boolean canFire(Place input) {
        return input != null && input.hasAtLeast(1);
    }

    public void fire(Place input) {
        if (!canFire(input)) {
            throw new IllegalStateException("Transición no habilitada");
        }
        input.removeTokens(1);
    }
}

