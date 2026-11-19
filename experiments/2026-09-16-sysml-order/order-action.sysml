package OrderExample {
    private import ScalarValues::*;

    action def ProcessOrder {
        first start;
        then action receiveOrder;
        then action checkStock {
            out available : Boolean;
        }
        then decide;
            if checkStock.available then shipOrder;
            else notifyOutOfStock;

        action shipOrder;
        then finish;

        action notifyOutOfStock;
        then finish;

        merge finish;
        then done;
    }
}
