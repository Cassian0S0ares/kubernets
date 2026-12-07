package com.example.tarefas;

import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class TarefaController {

    private final TarefaRepository repo;
    private final String versao;
    private final String mensagem;
    private final String pod = System.getenv().getOrDefault("HOSTNAME", "local");

    public TarefaController(TarefaRepository repo,
                            @Value("${app.versao:1.0}") String versao,
                            @Value("${app.mensagem:Ola do Kubernetes!}") String mensagem) {
        this.repo = repo;
        this.versao = versao;
        this.mensagem = mensagem;
    }

    // Mostra QUEM respondeu (o nome do Pod) e qual versão está rodando.
    @GetMapping("/info")
    public Map<String, String> info() {
        return Map.of("pod", pod, "versao", versao, "mensagem", mensagem);
    }

    @GetMapping("/tarefas")
    public List<Tarefa> listar() {
        return repo.findAll();
    }

    @PostMapping("/tarefas")
    public Tarefa criar(@RequestBody Tarefa tarefa) {
        return repo.save(tarefa);
    }

    @DeleteMapping("/tarefas/{id}")
    public void apagar(@PathVariable("id") Long id) {
        repo.deleteById(id);
    }

    // Queima CPU de propósito por "ms" milissegundos (usado no teste de carga).
    @GetMapping("/carga")
    public Map<String, Object> carga(@RequestParam(name = "ms", defaultValue = "200") long ms) {
        long fim = System.nanoTime() + ms * 1_000_000L;
        double x = 0;
        while (System.nanoTime() < fim) {
            x += Math.sqrt(x + 1);
        }
        return Map.of("pod", pod, "ms", ms, "resultado", x);
    }
}
