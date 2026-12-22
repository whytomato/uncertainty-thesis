import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.antlr.v4.runtime.*;
import org.wse.modelcopilot.metamodel.generated.kerml.elements.Element;
import org.wse.modelcopilot.metamodel.extension.psum.uncertainty.Uncertainty;
import org.wse.modelcopilot.text2modelparser.SysmlWithPSUMParserLexer;
import org.wse.modelcopilot.text2modelparser.SysmlWithPSUMParserParser;
import org.wse.modelcopilot.util.text2modelparser.base.CodeFileType;
import org.wse.modelcopilot.util.text2modelparser.base.ModelCodeParser;
import org.wse.modelcopilot.util.text2modelparser.base.ParseUtil;
import org.wse.modelcopilot.util.text2modelparser.base.Scope;
import org.wse.modelcopilot.util.text2modelparser.extension.psum.SysMLWithPSUMFile;
import org.wse.modelcopilot.util.text2modelparser.extension.psum.constraints.PSUMSemanticConstraints;

class CheckModel {
    public static void main(String[] args) throws Exception {
        String text = Files.readString(Path.of(args[0]));
        BaseErrorListener strict = new BaseErrorListener() {
            @Override public void syntaxError(Recognizer<?, ?> recognizer, Object token, int line,
                    int column, String message, RecognitionException cause) {
                throw new IllegalArgumentException("syntax " + line + ":" + column + " " + message);
            }
        };
        var lexer = new SysmlWithPSUMParserLexer(CharStreams.fromString(text));
        lexer.removeErrorListeners();
        lexer.addErrorListener(strict);
        var tokens = new CommonTokenStream(lexer);
        var grammar = new SysmlWithPSUMParserParser(tokens);
        grammar.removeErrorListeners();
        grammar.addErrorListener(strict);
        grammar.rootNamespace();
        if (tokens.LA(1) != Token.EOF) throw new IllegalArgumentException("syntax: trailing tokens");
        var file = new SysMLWithPSUMFile(text, Path.of(args[0]).getFileName().toString(), CodeFileType.PSUM, false, false,
                new ArrayList<>(), new ArrayList<>(), null, new ArrayList<>());
        var parser = new ModelCodeParser();
        var scope = new Scope();
        boolean library = args.length == 2 && args[1].equals("--library");
        if (library) ParseUtil.INSTANCE.parseLibrary(scope);
        var root = parser.resolveSingleFile(file, List.of(), scope, library);
        if (root == null || !parser.getWarningList().isEmpty())
            throw new IllegalStateException("Unresolved model " + parser.getWarningList());
        System.out.println("RESOLVED");
        // Upstream associates stereotype instances with their base SysML elements.
        List<Element> annotations = new ArrayList<>();
        for (var element : file.getElementList()) {
            for (var annotation : element.get_mcStereoType()) {
                if (annotation instanceof Uncertainty u && !annotations.contains(u)) {
                    annotations.add(u);
                    System.out.println("UNCERTAINTY " + element.getDeclaredName() + " "
                            + u.getNature() + " " + u.getReducibility());
                }
            }
        }
        new PSUMSemanticConstraints(annotations).processSemanticConstraints();
        System.out.println("VALID " + annotations.size());
    }
}
