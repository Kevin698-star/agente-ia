package io.ejemplo.redp;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PlaceTest {
    @Test
    void addAndRemoveTokens() {
        Place p = new Place("P", 1);
        assertEquals(1, p.getTokens());
        p.addTokens(2);
        assertEquals(3, p.getTokens());
        p.removeTokens(1);
        assertEquals(2, p.getTokens());
    }
}

